"""Account administration from the command line. There is no public sign-up: an administrator creates
each physician's account here and hands over the temporary password, which must be changed at first login.

    python manage.py create-user dr.example --name "Dr. Example"     prints a temporary password
    python manage.py create-user admin1 --role admin
    python manage.py list-users
    python manage.py reset-password dr.example                       new temporary password, signs out everywhere
    python manage.py disable-user dr.example | enable-user dr.example
    python manage.py unlock dr.example                               clears a lockout after failed logins
    python manage.py audit [--limit 50]                              recent sign-ins and predictions
"""
import argparse
import sys

from app import db, security


def _user(conn, username):
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row is None:
        sys.exit(f"No such user: {username}")
    return row


def create_user(a):
    pw = security.generate_temporary_password()
    with db.get_db() as conn:
        if conn.execute("SELECT 1 FROM users WHERE username = ?", (a.username,)).fetchone():
            sys.exit(f"User already exists: {a.username}")
        conn.execute("INSERT INTO users (username, full_name, role, password_hash, must_change_password, created_at) "
                     "VALUES (?,?,?,?,1,?)",
                     (a.username, a.name or "", a.role, security.hash_password(pw), db.iso(db.now())))
    db.audit("user_created", username=a.username, detail=f"role={a.role}")
    print(f"Created {a.role} '{a.username}'.\nTemporary password: {pw}\n"
          "Give it to the user privately; they must choose a new one at first sign-in.")


def list_users(a):
    with db.get_db() as conn:
        rows = conn.execute("SELECT username, full_name, role, is_active, must_change_password, locked_until, "
                            "last_login_at FROM users ORDER BY username").fetchall()
    if not rows:
        print("No users yet. Create one with: python manage.py create-user <username>")
    for r in rows:
        flags = [x for x, on in [("disabled", not r["is_active"]), ("temp-password", r["must_change_password"]),
                                 ("locked", r["locked_until"] and db.parse(r["locked_until"]) > db.now())] if on]
        print(f"{r['username']:<20} {r['role']:<7} {r['full_name']:<25} last login: {r['last_login_at'] or '-'}"
              f"  {' '.join(flags)}")


def reset_password(a):
    pw = security.generate_temporary_password()
    with db.get_db() as conn:
        u = _user(conn, a.username)
        conn.execute("UPDATE users SET password_hash = ?, must_change_password = 1, failed_logins = 0, "
                     "locked_until = NULL WHERE id = ?", (security.hash_password(pw), u["id"]))
    security.delete_user_sessions(u["id"])
    db.audit("password_reset", user_id=u["id"], username=u["username"])
    print(f"New temporary password for '{u['username']}': {pw}")


def set_active(a, active):
    with db.get_db() as conn:
        u = _user(conn, a.username)
        conn.execute("UPDATE users SET is_active = ? WHERE id = ?", (int(active), u["id"]))
    if not active:
        security.delete_user_sessions(u["id"])
    db.audit("user_enabled" if active else "user_disabled", user_id=u["id"], username=u["username"])
    print(f"{'Enabled' if active else 'Disabled'} '{u['username']}'.")


def unlock(a):
    with db.get_db() as conn:
        u = _user(conn, a.username)
        conn.execute("UPDATE users SET failed_logins = 0, locked_until = NULL WHERE id = ?", (u["id"],))
    print(f"Unlocked '{u['username']}'.")


def show_audit(a):
    with db.get_db() as conn:
        rows = conn.execute("SELECT ts, event, username, ip, detail FROM audit_log ORDER BY id DESC LIMIT ?",
                            (a.limit,)).fetchall()
    for r in reversed(rows):
        print(f"{r['ts']}  {r['event']:<22} {r['username'] or '-':<20} {r['ip'] or '-':<15} {r['detail'] or ''}")


def main():
    db.init_db()
    p = argparse.ArgumentParser(description="ToxPredict account administration")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create-user"); c.add_argument("username"); c.add_argument("--name")
    c.add_argument("--role", choices=["doctor", "admin"], default="doctor"); c.set_defaults(fn=create_user)
    sub.add_parser("list-users").set_defaults(fn=list_users)
    for name, fn in [("reset-password", reset_password), ("unlock", unlock),
                     ("disable-user", lambda a: set_active(a, False)), ("enable-user", lambda a: set_active(a, True))]:
        s = sub.add_parser(name); s.add_argument("username"); s.set_defaults(fn=fn)
    au = sub.add_parser("audit"); au.add_argument("--limit", type=int, default=50); au.set_defaults(fn=show_audit)
    a = p.parse_args()
    if getattr(a, "username", None) and not (1 <= len(a.username) <= 64 and a.username.isprintable()
                                             and " " not in a.username):
        sys.exit("Usernames are 1-64 characters, no spaces.")
    a.fn(a)


if __name__ == "__main__":
    main()
