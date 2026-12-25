# Install Tender Price

You do this once. [Back to how it works](README.md).

Find the tool you use:

| You use | Follow |
|---|---|
| Claude app, and the company has Claude Team or Enterprise | [Option A](#option-a-set-it-up-for-everyone). **Best choice.** One person sets it up and staff install nothing |
| Claude app, only for yourself | [Option B](#option-b-claude-app-only-for-you) |
| Claude Code | [Option C](#option-c-claude-code) |
| ChatGPT | [Option D](#option-d-chatgpt) |
| Codex, Cursor, GitHub Copilot, Gemini CLI or Google Antigravity | [Option E](#option-e-other-ai-tools) |

If your AI tool cannot add skills or run Python files, do not use it for this. It would guess the price.

The [helpers](README.md#who-does-the-work) come with options A and C, and work in Claude Code and Cowork. Everywhere else the AI does the same steps by itself.

**The file for options B, D and E:** [download tender-price.zip](https://github.com/afiqiqmal/tender-price/releases/latest/download/tender-price.zip). Do not unzip it.

## Option A: set it up for everyone

An owner of the company's Claude account does this once:

1. Make your company's own private copy, because Claude lists only private repositories here. Open [GitHub's import page](https://github.com/new/import), paste `https://github.com/afiqiqmal/tender-price`, choose your company as the owner, and choose **Private**.
2. In Claude, open **Organization settings**, then **Plugins & skills**. Choose **Add**, then **Sync from GitHub**.
3. If Claude asks, choose **Connect to GitHub** and let the Claude GitHub App see your copy.
4. Enter the name of your copy, such as `your-company/tender-price`.
5. Keep **Sync automatically** on, so staff get every change you make to your copy.
6. Under **Default access**, choose **Installed by default**.
7. Choose **Create**.
8. Open the **Policy** tab and check that **Cloud code execution and file creation** is on. The calculator needs it.

Staff do not need a GitHub account. They open a new chat and go to [price a tender](README.md#what-you-can-ask).

## Option B: Claude app, only for you

1. Download `tender-price.zip` from the link above.
2. In Claude, choose **Plugins** in the side menu, then **Add**, then **Upload plugin**.
3. Choose `tender-price.zip`.
4. Open **Settings**, then **Capabilities**, and turn on **Code execution and file creation**. With a company account, the account owner controls this.

No **Plugins** in your side menu? Choose **Customize**, **Skills**, **+**, **Create skill**, then **Upload a skill**.

## Option C: Claude Code

Type these one at a time:

```
/plugin marketplace add afiqiqmal/tender-price
/plugin install tender-price@tender-price
/reload-plugins
```

## Option D: ChatGPT

This needs ChatGPT Business, Enterprise, Healthcare or Edu, and your administrator must allow skill uploads.

1. Download `tender-price.zip` from the link above.
2. In ChatGPT, choose **Plugins** in the side menu, then the **Skills** tab.
3. Choose **Add**, then **Upload from your computer**, and choose the file.
4. Wait for ChatGPT to finish checking it.
5. In a new chat, type `@` and pick `tender-price`.

## Option E: other AI tools

1. Download `tender-price.zip` from the link above and leave it in your Downloads folder.
2. Open your AI tool and paste this:

   ```
   Unzip tender-price.zip from my Downloads folder. Put the whole tender-price folder in the .agents/skills folder inside my home folder. Then tell me if .agents/skills/tender-price/SKILL.md is there.
   ```

3. If it asks to copy the files, say yes.
4. Close the tool and open it again. Start your first message with "Use the tender-price skill".

For GitHub Copilot in VS Code, change `.agents/skills` to `.copilot/skills` in both places.

## If something goes wrong

| What you see | What to do |
|---|---|
| The AI answers without showing a list or a table | Type "Use the tender-price skill". If it cannot find it, install it again |
| It says it cannot run code or files | Turn on code execution. See step 4 of option B, or step 8 of option A |
| It says `openpyxl` or Python is missing | Type "Install what you need". If that fails, ask IT to install Python 3 and `openpyxl` |
| The download link does not open | Open [all releases](https://github.com/afiqiqmal/tender-price/releases) and download `tender-price.zip` from the newest one |
| Claude does not accept the ZIP file | Use the other menu described in option B |
| It asks for our figures again | Attach your saved figures file, `our-rates.xlsx`. See [Our figures](README.md#our-figures) |

## Get a newer version

| Tool | What to do |
|---|---|
| Option A | Staff do nothing. The account owner updates the company's copy, and Claude follows it |
| Option B or D | Delete the old one, then upload the new file |
| Option C | Type `/plugin`, open **Installed**, choose `tender-price`, then **Update now**. Then type `/reload-plugins` |
| Option E | Repeat the steps and say yes to replacing the old folder |

## How these steps were checked

The install steps were checked on 25 December 2026. Option C was tried. The others follow each tool's own help pages and have not been tried yet: [Claude app](https://support.claude.com/en/articles/12512180-use-skills-in-claude), [Claude for everyone](https://claude.com/docs/plugins/org-sync), [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt), [Codex](https://learn.chatgpt.com/docs/build-skills), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Antigravity](https://antigravity.google/docs/skills).
