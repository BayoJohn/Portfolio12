begin;

alter table public.editorial_articles
  add column seo_title text not null default '' check (char_length(seo_title) <= 180),
  add column source_references jsonb not null default '[]'
    check (jsonb_typeof(source_references) = 'array' and jsonb_array_length(source_references) <= 12),
  add column home_feature_rank smallint check (home_feature_rank between 1 and 3),
  add column home_pick_rank smallint check (home_pick_rank between 1 and 3);

alter table public.editorial_sessions
  add column purpose text not null default 'studio' check (purpose in ('studio', 'reader'));
create index editorial_session_user_index on public.editorial_sessions (user_id);

create table public.account_roles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null check (role in ('member', 'administrator', 'editor', 'moderator'))
);
alter table public.account_roles enable row level security;
revoke all on public.account_roles from public, anon, authenticated;
grant select, insert, update, delete on public.account_roles to service_role;

-- A verified Auth user has member permissions by default. Only privileged provisioning assigns roles.
create function public.is_stacked_administrator() returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.account_roles
    where user_id = (select auth.uid()) and role = 'administrator'
  );
$$;
revoke all on function public.is_stacked_administrator() from public, anon, authenticated;
grant execute on function public.is_stacked_administrator() to authenticated;

create table public.reader_profiles (
  user_id uuid primary key references auth.users(id) on delete cascade default auth.uid(),
  username text unique not null check (username ~ '^[a-z][a-z0-9_]{2,29}$'),
  display_name text not null check (char_length(btrim(display_name)) between 1 and 80),
  avatar_url text not null default ''
    check (char_length(avatar_url) <= 1000 and (avatar_url = '' or avatar_url ~ '^https://[a-zA-Z0-9.-]+(:[0-9]{1,5})?([/?#][^[:space:]]*)?$'
      and position(chr(92) in avatar_url) = 0)),
  biography text not null default '' check (char_length(biography) <= 600),
  interests text not null default '' check (char_length(interests) <= 300),
  created_at timestamptz not null default now()
);

create function public.stacked_account_created_at() returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  select created_at into new.created_at from auth.users
  where id = new.user_id and email_confirmed_at is not null;
  if not found then raise exception 'Verified account required'; end if;
  return new;
end;
$$;
revoke all on function public.stacked_account_created_at() from public, anon, authenticated;
create trigger stacked_profile_creation before insert on public.reader_profiles
for each row execute function public.stacked_account_created_at();

alter table public.reader_profiles enable row level security;
revoke all on public.reader_profiles from public, anon, authenticated;
grant select on public.reader_profiles to anon, authenticated;
grant insert (username, display_name, avatar_url, biography, interests),
      update (username, display_name, avatar_url, biography, interests)
on public.reader_profiles to authenticated;
create policy reader_profiles_public on public.reader_profiles for select to anon, authenticated using (true);
create policy reader_profiles_insert on public.reader_profiles for insert to authenticated
  with check (user_id = (select auth.uid()));
create policy reader_profiles_update on public.reader_profiles for update to authenticated
  using (user_id = (select auth.uid()) or (select public.is_stacked_administrator()))
  with check (user_id = (select auth.uid()) or (select public.is_stacked_administrator()));

-- Keep this bucket service-only even if the project has permissive policies for other buckets.
create policy stacked_editorial_storage_private on storage.objects as restrictive
  for all to anon, authenticated
  using (bucket_id <> 'editorial-images')
  with check (bucket_id <> 'editorial-images');

commit;
