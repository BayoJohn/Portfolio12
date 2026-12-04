"""Member writing and moderation views."""
from editorial.views import layout, options, text

ROOT = "/account/articles/"
ADMIN = "/admin/community/"
STATES = {"draft": "Draft", "review": "Awaiting approval", "changes": "Corrections requested",
          "rejected": "Rejected", "published": "Published"}


def article_title(row, *, moderation=False):
    if moderation and row["state"] != "review" and row.get("snapshot"):
        return row["snapshot"]["title"]
    return row["title"] or "Untitled draft"


def listing(rows, *, moderation=False):
    root = ADMIN if moderation else ROOT
    items = "".join(
        f'<li><a href="{root}{row["id"]}/">{text(article_title(row, moderation=moderation))}</a>'
        f'<span>{STATES[row["state"]]}'
        + (' · Published version live' if row.get("snapshot") and row["state"] != "published" else '')
        + '</span></li>' for row in rows
    )
    links = ('<p><a href="/admin/">Editorial dashboard</a></p>' if moderation else
             f'<p><a class="button" href="{ROOT}new/">Create article</a> '
             '<a href="/account/settings/">Profile settings</a></p>')
    return layout("Community moderation" if moderation else "My Articles", links +
                  (f'<ul class="article-list">{items}</ul>' if items else '<p>No articles yet.</p>'),
                  logged_in=moderation)


def status(row):
    public_link = (f'<p><a href="/community/{row["slug"]}/">View published version</a></p>'
                   if row.get("snapshot") else "")
    return f'<p><strong>{STATES[row["state"]]}</strong></p>' + (
        f'<p>{text(row["reason"])}</p>' if row.get("reason") else "") + public_link


def editor(row, categories, *, error="", is_new=False, notice=""):
    article_id = row["id"]
    action = ROOT + ("new/" if is_new else article_id + "/")
    heading = "Write an article"
    links = f'<p><a href="{ROOT}">My Articles</a></p>'
    preview = f'<p><a href="{ROOT}{article_id}/preview/">Preview saved article</a></p>'
    if row["state"] == "review":
        return layout(heading, links + status(row) + preview)
    category_options = options([("", "Select a category"), *((item["id"], item["name"]) for item in categories)],
                               row.get("category_id") or "")
    fields = (
        f'<label>Headline<input name="title" value="{text(row.get("title"))}" maxlength="180"></label>'
        f'<label>Summary<textarea name="summary" maxlength="500" rows="2">{text(row.get("summary"))}</textarea></label>'
        f'<label>Technology category<select name="category_id">{category_options}</select></label>'
        f'<label>Tags <small>Separate up to 12 tags with commas.</small>'
        f'<input name="tags" maxlength="500" value="{text(", ".join(row.get("tags", [])))}"></label>'
    )
    cover = ""
    if row.get("image_key"):
        cover = (f'<img class="cover" src="/account/article-media/{row["image_key"]}.webp" alt="{text(row.get("image_alt"))}">'
                 '<label class="checkbox"><input type="checkbox" name="remove_image" value="1"> Remove featured image</label>')
    tools = (("heading", "Heading"), ("bold", "Bold"), ("italic", "Italic"), ("list", "List"),
             ("ordered", "Numbered list"), ("link", "Link"), ("quote", "Quote"),
             ("code", "Code"), ("image", "Inline image"), ("table", "Table"))
    toolbar = '<div class="editor-tools" aria-label="Markdown formatting" role="group" hidden>' + "".join(
        f'<button type="button" data-format="{key}">{label}</button>' for key, label in tools) + '</div>'
    version = f'<input type="hidden" name="version" value="{text(row.get("updated_at"))}">'
    form = (f'<form data-member-editor method="post" action="{action}" enctype="multipart/form-data">'
            f'<input type="hidden" name="article_id" value="{article_id}">{version}{fields}{toolbar}'
            f'<label>Article body (Markdown)<textarea name="body" maxlength="150000" rows="18">{text(row.get("body"))}</textarea></label>'
            f'{cover}<label>Featured image (JPEG, PNG or WebP)<input name="image" type="file" accept="image/jpeg,image/png,image/webp"></label>'
            f'<label>Featured image description<input name="image_alt" maxlength="300" value="{text(row.get("image_alt"))}"></label>'
            f'<p role="status" data-draft-status>{text(notice)}</p><div class="member-editor-actions">'
            '<button name="intent" value="save">Save draft</button>'
            '<button name="intent" value="preview">Save and preview</button>'
            '<button name="intent" value="submit">Submit for review</button></div></form>')
    delete = ""
    if not row.get("snapshot"):
        delete = (f'<p data-delete-draft{" hidden" if is_new else ""}>'
                  f'<a href="{ROOT}{article_id}/delete/">Delete draft</a></p>')
    alert = f'<p role="alert">{text(error)}</p>' if error else ""
    return layout(heading, links + alert + (status(row) if not is_new else "") + form + delete +
                  '<script src="/assets/js/studio-editor.js" defer></script>'
                  '<script src="/assets/js/member-editor.js" defer></script>')


def confirm_delete(row):
    return layout("Delete this draft?", f'<p>{text(row["title"] or "Untitled draft")}</p>'
                  f'<form method="post" action="{ROOT}{row["id"]}/delete/">'
                  f'<input type="hidden" name="version" value="{text(row["updated_at"])}">'
                  f'<button>Delete draft</button></form><p><a href="{ROOT}{row["id"]}/">Cancel</a></p>')


def moderation(row, author, *, own_submission=False):
    path = f'{ADMIN}{row["id"]}/'
    controls = ""
    if own_submission:
        controls = '<p>Another administrator must moderate this article.</p>'
    elif row["state"] == "review" or row.get("snapshot"):
        choices = []
        if row["state"] == "review":
            choices.extend((("published", "Approve and publish"), ("changes", "Request corrections"),
                            ("rejected", "Reject submission")))
        if row.get("snapshot"):
            choices.append(("draft", "Unpublish"))
        buttons = "".join(f'<button name="decision" value="{key}">{label}</button>' for key, label in choices)
        controls = (f'<form method="post" action="{path}"><input type="hidden" name="version" value="{text(row["updated_at"])}">'
                    '<label>Reason for requesting corrections, rejecting, or unpublishing'
                    '<textarea name="reason" maxlength="1000" rows="3"></textarea></label>'
                    f'<div class="member-editor-actions">{buttons}</div></form>')
    return layout(article_title(row, moderation=True), f'<p><a href="{ADMIN}">Moderation queue</a></p>'
                  f'<p>By <a href="/members/{text(author["username"])}/">{text(author["display_name"])}</a></p>'
                  + status(row) + f'<p><a href="{path}preview/">{"Preview submission" if row["state"] == "review" else "View approved version"}</a></p>'
                  + controls, logged_in=True)
