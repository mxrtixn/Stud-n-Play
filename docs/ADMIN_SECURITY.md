# Hamza admin security — quick guide

## Sign in

1. Run `START_WINDOWS.bat` from the extracted folder.
2. On first launch, open `data/ADMIN_FIRST_LOGIN.txt` on **your own computer**.
3. Copy the 36-character password into your password manager.
4. Use the regular website sign-in form: username **Hamza**, generated password.
5. The private first-login file is deleted on successful admin login.
6. Open **Admin center** in the left sidebar. Students cannot see that link.

## What the admin can see

Only the admin can view the AI provider/status, Ollama model name, enabled optional AI features, and platform-wide aggregated metrics. Real API keys, password hashes, `.env` contents, cookies and raw database dumps are not visible to anyone through the website (including the admin). The server administrator can edit `.env` on their own machine.

## Change password

Admin center > Admin password. Provide the current password and a new password of 20+ characters using lower/uppercase, digits and special characters. Your sessions are revoked.

## Lost access

Stop the backend and run `RESET_ADMIN_WINDOWS.bat` or `RESET_ADMIN_LINUX_MAC.sh`. A new random 36-character password is written to your local `data/ADMIN_FIRST_LOGIN.txt`. Existing admin sessions are revoked.

## Upgrade from previous archive

Keep the previous `.env` and `data/` folder. Replace source files and run the new launcher. Automatic database migration preserves student accounts. **Never distribute `.env`, the database or the first-login password file.**

## Threat boundary

The app is a **local development MVP**. It has server-side role enforcement and basic login throttling; it has not received a professional security audit and should not be deployed publicly without additional hardening. Use HTTPS and secure cookies, add comprehensive CSRF and rate-limit protections, and protect your host machine and local files.
