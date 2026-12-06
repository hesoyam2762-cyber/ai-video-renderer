# Template One credentials and portability

## Durable project layer

The canonical Template One skill lives at `project-skills/template-one-video-production` inside the video workspace. `AGENTS.md` routes every project chat to that skill. `pipeline/Initialize-TemplateOneMachine.ps1 -InstallSkill` copies the canonical version into the current user's Codex skills directory for automatic discovery.

This makes the workflow, configuration, cleanup policy, render method, QA gates, publication settings, and service map portable with the project.

## Machine-secure access layer

Reusable credentials remain in the machine's protected stores:

- Gemini TTS key: `%USERPROFILE%\.codex\secrets\gemini-video-tts.dpapi`, decrypted only through `pipeline/Load-GeminiVideoTtsKey.ps1` for the current Windows user.
- YouTube OAuth desktop client and refresh token: `%APPDATA%\AveroVideoPipeline\YouTube\client_secret.json` and `token.json`.
- GitHub Actions access: GitHub CLI token in the operating-system credential store.
- Google Colab: the official Colab CLI/account session and the reusable `video-render-t4` session when present.

All chats on the same computer reuse these locations automatically. Cleanup must never delete them.

## New computer behavior

Secrets must not be committed into the project or a public repository. Therefore a new computer requires a one-time secure bootstrap:

1. Copy or clone the workspace.
2. Run `pipeline/Initialize-TemplateOneMachine.ps1 -InstallSkill`.
3. Restore the Gemini key through a secure secret transfer or create a replacement key and let the bootstrap wrap it for the new Windows user.
4. Complete one Google OAuth authorization for the existing YouTube client/channel.
5. Complete one GitHub CLI login for the renderer repository.
6. Authenticate the official Colab CLI only if a GPU task actually needs Colab.

After this bootstrap, every chat in the project can use the same APIs without reconfiguration.

It is technically unsafe to make active provider sessions appear on an unrelated computer without either transferring secrets or authenticating that computer. Do not solve portability by storing plaintext keys, OAuth refresh tokens, browser cookies, or passwords in `AGENTS.md`, project files, Git, chat, or render artifacts.

If zero-interaction machine changes become mandatory, use a private external secret vault or dedicated remote workflows with repository secrets. That is a separate security decision because it grants persistent remote access to the YouTube channel and API billing project.
