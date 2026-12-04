begin;

create table public.community_articles (
  id uuid primary key,
  author_id uuid not null default auth.uid() references public.reader_profiles(user_id) on delete cascade,
  slug text unique not null check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and char_length(slug) <= 100),
  title text not null default '' check (char_length(title) <= 180),
  summary text not null default '' check (char_length(summary) <= 500),
  body text not null default '' check (char_length(body) <= 150000),
  category_id uuid references public.editorial_categories(id) on delete restrict,
  tags text[] not null default '{}' check (cardinality(tags) <= 12 and char_length(array_to_string(tags, ',')) <= 500),
  image_key uuid unique,
  image_alt text not null default '' check (char_length(image_alt) <= 300),
  state text not null default 'draft' check (state in ('draft', 'review', 'published', 'changes', 'rejected')),
  reason text not null default '' check (char_length(reason) <= 1000),
  moderated_by uuid,
  snapshot jsonb,
  first_published_at timestamptz,
  updated_at timestamptz not null default clock_timestamp()
);

create index community_articles_owner on public.community_articles (author_id, updated_at desc);
create index community_articles_queue on public.community_articles (state, updated_at);
create index community_articles_public on public.community_articles (id) where snapshot is not null;
create index community_articles_cover on public.community_articles ((snapshot ->> 'image_key')) where snapshot is not null;

alter table public.community_articles enable row level security;
revoke all on public.community_articles from public, anon, authenticated;
grant select, delete on public.community_articles to authenticated;
grant insert (id, slug, title, summary, body, category_id, tags, image_key, image_alt),
      update (title, summary, body, category_id, tags, image_key, image_alt, state)
  on public.community_articles to authenticated;
grant select, update on public.community_articles to service_role;
grant select on public.reader_profiles to service_role;

create policy community_articles_read_own on public.community_articles for select to authenticated
  using (author_id = (select auth.uid()));
create policy community_articles_insert_own on public.community_articles for insert to authenticated
  with check (author_id = (select auth.uid()));
create policy community_articles_update_own on public.community_articles for update to authenticated
  using (author_id = (select auth.uid())) with check (author_id = (select auth.uid()));
create policy community_articles_delete_own_drafts on public.community_articles for delete to authenticated
  using (author_id = (select auth.uid()) and state in ('draft', 'changes', 'rejected') and snapshot is null);

create function public.community_article_lifecycle() returns trigger
language plpgsql set search_path = ''
as $$
declare
  category jsonb;
begin
  if tg_op = 'INSERT' then
    return new;
  end if;

  if (new.id, new.author_id, new.slug) is distinct from (old.id, old.author_id, old.slug) then
    raise exception 'Article identity is permanent';
  end if;

  new.updated_at := clock_timestamp();
  new.first_published_at := old.first_published_at;
  new.snapshot := old.snapshot;
  if current_user = 'service_role' then
    if new.moderated_by is null or new.moderated_by = old.author_id or not exists (
      select 1 from public.account_roles where user_id = new.moderated_by and role = 'administrator'
    ) then
      raise exception 'An independent administrator is required';
    end if;
    if (new.title, new.summary, new.body, new.category_id, new.tags, new.image_key, new.image_alt)
       is distinct from (old.title, old.summary, old.body, old.category_id, old.tags, old.image_key, old.image_alt) then
      raise exception 'Moderation cannot edit a submission';
    end if;
    if old.state = 'review' and new.state = 'published' then
      select jsonb_build_object('name', name, 'section', section) into strict category
        from public.editorial_categories where id = old.category_id;
      new.first_published_at := coalesce(old.first_published_at, now());
      new.snapshot := jsonb_build_object(
        'title', old.title, 'summary', old.summary, 'body', old.body, 'tags', old.tags,
        'image_key', old.image_key, 'image_alt', old.image_alt, 'category', category,
        'published_at', new.first_published_at, 'updated_at', new.updated_at
      );
      new.reason := '';
    elsif old.state = 'review' and new.state in ('changes', 'rejected') then
      if btrim(new.reason) = '' then raise exception 'A reason is required'; end if;
    elsif old.snapshot is not null and new.state = 'draft' then
      if btrim(new.reason) = '' then raise exception 'A reason is required'; end if;
      new.snapshot := null;
    else
      raise exception 'Invalid moderation transition';
    end if;
    return new;
  end if;

  if old.state = 'review' then raise exception 'Submission awaits review'; end if;
  if new.state is distinct from old.state then
    if new.state <> 'review' then raise exception 'Invalid author transition'; end if;
    if btrim(new.title) = '' or btrim(new.summary) = '' or btrim(new.body) = '' or new.category_id is null
       or (new.image_key is not null and btrim(new.image_alt) = '') then
      raise exception 'A complete article is required';
    end if;
    new.reason := '';
  else
    new.state := 'draft';
  end if;
  return new;
end;
$$;

create trigger community_article_lifecycle before insert or update on public.community_articles
for each row execute function public.community_article_lifecycle();

commit;
