"""Server-rendered reader account forms."""
from editorial.views import layout, text

ROOT = "/account/"
EMAIL = '<label>Email<input type="email" name="email" autocomplete="email" value="{email}" maxlength="254" required></label>'
PASSWORD = '<label>Password<input type="password" name="password" autocomplete="current-password" maxlength="512" required></label>'
NEW_PASSWORD = ('<label>New password<input type="password" name="password" autocomplete="new-password" '
                'minlength="12" maxlength="72" required></label>')
CODE = ('<label>Email code<input name="code" inputmode="numeric" autocomplete="one-time-code" '
        'pattern="[0-9]{6,8}" required></label>')
ACTIONS = {
    "sign-in": ("Log in", EMAIL + PASSWORD, '<a href="/account/forgot/">Forgot password?</a> · '
                                             '<a href="/account/register/">Sign up</a>'),
    "register": ("Sign up", EMAIL + NEW_PASSWORD, '<a href="/account/verify/">Enter a verification code</a>'),
    "verify": ("Verify email", EMAIL + CODE, '<a href="/account/resend/">Request a new verification code</a> · '
                                      '<a href="/account/sign-in/">Log in</a>'),
    "resend": ("Request verification code", EMAIL, '<a href="/account/verify/">Enter a verification code</a>'),
    "forgot": ("Request reset code", EMAIL, '<a href="/account/reset/">Enter a password reset code</a>'),
    "reset": ("Reset password", EMAIL + CODE + NEW_PASSWORD, '<a href="/account/forgot/">Request a new code</a>'),
    "delete": ("Permanently delete account", PASSWORD, '<a href="/account/settings/">Cancel</a>'),
}
PROFILE_FIELDS = (
    ("username", "Public username", 30, True),
    ("display_name", "Display name", 80, True),
    ("avatar_url", "Profile picture URL (HTTPS)", 1000, False),
    ("biography", "Biography", 600, False),
    ("interests", "Technology interests", 300, False),
)


def alert(message):
    return f'<p role="status">{text(message)}</p>' if message else ""


def page(action, message="", *, email="", create=False):
    label, controls, links = ACTIONS[action]
    controls = controls.replace("{email}", text(email))
    if create and action == "sign-in":
        controls += '<input type="hidden" name="next" value="create">'
    title = {"forgot": "Forgot password", "delete": "Delete account"}.get(action, label)
    if action == "delete":
        message = message or "Confirm your password to permanently delete your account and public profile."
    return layout(title, alert(message) +
                  f'<form method="post" action="{ROOT}{action}/">{controls}<button>{label}</button></form>'
                  f'<p>{links}</p>', brand="StackedByBayo")


def settings(user, profile, message=""):
    fields = []
    for name, label, limit, required in PROFILE_FIELDS:
        attrs = f'name="{name}" maxlength="{limit}"' + (" required" if required else "")
        value = text(profile.get(name))
        if name == "biography":
            control = f'<textarea {attrs} rows="4">{value}</textarea>'
        else:
            if name == "username":
                attrs += ' pattern="[a-z][a-z0-9_]{2,29}" aria-describedby="username-hint"'
            control = f'<input {attrs} value="{value}" type="{"url" if name == "avatar_url" else "text"}">'
        if name == "username":
            control += '<small id="username-hint">Use 3–30 lowercase letters, numbers or underscores. Start with a letter.</small>'
        fields.append(f'<label>{label}{control}</label>')
    public_link = (f'<p><a href="/members/{text(profile["username"])}/">View public profile</a></p>'
                   if profile.get("username") and not message else "")
    return layout("Account settings", alert(message) + f'<p>Signed in as {text(user.get("email"))}</p>'
                  + public_link + '<h2>Public profile</h2><p>Saving makes these profile fields visible to anyone.</p>'
                  '<form method="post" action="/account/settings/">' + "".join(fields)
                  + '<button>Save profile</button></form><p><a href="/account/forgot/">Reset password</a> · '
                  '<a href="/account/delete/">Delete account</a></p>'
                  '<form action="/account/sign-out/" method="post"><button>Sign out</button></form>',
                  brand="StackedByBayo")


def public_profile(profile, articles=()):
    avatar = (f'<img class="avatar" src="{text(profile["avatar_url"])}" alt="" width="96" height="96" '
              'referrerpolicy="no-referrer">' if profile["avatar_url"] else "")
    items = "".join(f'<li><a href="/community/{text(row["slug"])}/">{text(row["snapshot"]["title"])}</a></li>'
                    for row in articles)
    published = f'<h2>Published articles</h2><ul>{items}</ul>' if items else ""
    return layout(profile["display_name"], avatar + f'<p>@{text(profile["username"])}</p>'
                  f'<p>{text(profile["biography"])}</p><p>{text(profile["interests"])}</p>'
                  f'<p>Member since {text(profile["created_at"][:10])}</p>' + published, brand="StackedByBayo")
