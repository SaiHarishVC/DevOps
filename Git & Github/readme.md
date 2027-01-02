# Git & GitHub with Visual Studio Code

A practical beginner-to-intermediate guide to Git, GitHub, and everyday source-control workflows using Visual Studio Code (VS Code) and Windows PowerShell.

![Git and GitHub learning overview](assets/git-github-overview.png)

## Table of Contents

- [1. Introduction](#1-introduction)
- [2. Prerequisites and installation](#2-prerequisites-and-installation)
- [3. Configure Git](#3-configure-git)
- [4. Understand the Git workflow](#4-understand-the-git-workflow)
- [5. Essential Git commands](#5-essential-git-commands)
- [6. Connect to GitHub](#6-connect-to-github)
- [7. GitHub authentication](#7-github-authentication)
- [8. Branching and merging](#8-branching-and-merging)
- [9. Undo changes safely](#9-undo-changes-safely)
- [10. Use `.gitignore`](#10-use-gitignore)
- [11. Git in Visual Studio Code](#11-git-in-visual-studio-code)
- [12. Collaborate using Pull Requests](#12-collaborate-using-pull-requests)
- [13. Hands-on project](#13-hands-on-project)
- [14. Troubleshooting](#14-troubleshooting)
- [15. Best practices](#15-best-practices)
- [16. Official learning resources](#16-official-learning-resources)
- [17. Scope and next modules](#17-scope-and-next-modules)

## 1. Introduction

### What is Git?

Git is a distributed version control system. It tracks changes to files, records project history, supports branching, and helps developers collaborate without overwriting one another's work.

### What is GitHub?

GitHub is a cloud platform for hosting Git repositories. It adds collaboration features such as Pull Requests, code reviews, issue tracking, and project discussions.

| Git | GitHub |
|---|---|
| Version control software | Cloud-based Git hosting and collaboration platform |
| Runs locally | Accessed through a browser, API, or integrations |
| Records project history | Hosts remote repositories and collaboration workflows |
| Can work offline | Internet is needed for remote operations |

## 2. Prerequisites and installation

### 2.1 Install Git for Windows

Download and install Git from [https://git-scm.com/downloads](https://git-scm.com/downloads).

During installation, the default options are suitable for most learners. Ensure Git is available from the command line.

Verify in PowerShell:

```powershell
git --version
```

### 2.2 Install Visual Studio Code

Download VS Code from [https://code.visualstudio.com/](https://code.visualstudio.com/).

VS Code includes built-in Git integration. You do not need an extension for basic staging, committing, branching, pushing, or pulling.

### 2.3 Create a GitHub account

Create or access an account at [https://github.com/](https://github.com/).

### 2.4 Verify the tools

```powershell
git --version
code --version
```

If `code` is not recognized, open VS Code from the Start menu and use **File → Open Folder**. The `code` command can also be enabled through the VS Code command-line/PATH setup for Windows.

## 3. Configure Git

Set the name and email that Git records in new commits:

```powershell
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Set the default initial branch name:

```powershell
git config --global init.defaultBranch main
```

Review configuration:

```powershell
git config --global --list
git config user.name
git config user.email
```

**Note:** Commit identity is not the same as GitHub authentication. Setting your name and email does not sign you in to GitHub.

## 4. Understand the Git workflow

Git commonly uses three local areas:

1. **Working directory:** files you create or edit.
2. **Staging area:** changes selected for the next commit.
3. **Local repository:** committed project history.

```text
Working Directory --git add--> Staging Area --git commit--> Local Repository
                                                                  |
                                                               git push
                                                                  v
                                                          GitHub Remote
```

A commit is saved locally. `git push` sends commits to the remote repository on GitHub.

## 5. Essential Git commands

### Start and inspect a repository

```powershell
git init
git status
git log
git log --oneline
```

### Stage and commit

```powershell
git add README.md
git add .
git commit -m "Add project documentation"
```

`git add .` stages changes under the current directory. Review `git status` before committing.

### Inspect changes

```powershell
git diff
git diff --staged
```

### Remove or rename tracked files

```powershell
git rm filename.txt
git mv oldname.txt newname.txt
```

### Inspect repository remotes

```powershell
git remote -v
```

## 6. Connect to GitHub

### 6.1 Create a remote repository

1. Sign in at GitHub.
2. Select **+ → New repository**.
3. Enter a repository name.
4. Choose Public or Private.
5. For an existing local project, it is simplest to create the remote without adding a README, license, or `.gitignore` initially.
6. Select **Create repository**.

### 6.2 Add the remote URL

For HTTPS:

```powershell
git remote add origin https://github.com/USERNAME/REPOSITORY.git
```

For SSH:

```powershell
git remote add origin git@github.com:USERNAME/REPOSITORY.git
```

Check the remote:

```powershell
git remote -v
```

### 6.3 Push the first commit

If the local branch is already named `main`:

```powershell
git push -u origin main
```

If needed, rename the current branch first:

```powershell
git branch -M main
git push -u origin main
```

The `-u` option sets the upstream tracking branch. Later, `git push` and `git pull` can usually be used without specifying the remote and branch.

### 6.4 Clone an existing repository

```powershell
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

### 6.5 Fetch and pull

```powershell
git fetch
git pull
```

`git fetch` downloads remote information without integrating it into the current branch. `git pull` fetches and then integrates the remote changes.

## 7. GitHub authentication

GitHub account passwords are not accepted as Git passwords for HTTPS Git operations. Use Git Credential Manager, a Personal Access Token where appropriate, or SSH.

### 7.1 HTTPS with Git Credential Manager (recommended starting point)

Git for Windows commonly includes Git Credential Manager (GCM), which can securely manage credentials and use browser-based sign-in.

**Step 1 – Check whether GCM is available:**

```powershell
git credential-manager --version
```

If the command is unavailable, install or update Git for Windows, or install GCM using the instructions at [https://github.com/git-ecosystem/git-credential-manager](https://github.com/git-ecosystem/git-credential-manager).

**Step 2 – Configure the credential helper if required:**

```powershell
git config --global credential.helper manager
```

Check the configured helper:

```powershell
git config --global credential.helper
```

**Step 3 – Trigger authentication:**

From a repository with an HTTPS remote, run an operation that needs GitHub access:

```powershell
git push -u origin main
```

If authentication is needed, GCM should prompt you to sign in, commonly by opening a browser. Sign in to GitHub and approve the requested authorization. Return to the terminal and allow Git to continue.

**Step 4 – Verify:**

```powershell
git fetch
git push
```

A successful operation confirms that authentication and repository permissions are working. GCM securely manages the credential; do not copy tokens into your project files.

### 7.2 Personal Access Token (PAT)

A PAT is a token that can authenticate HTTPS Git operations. It is useful when a workflow specifically requires token-based authentication. For many interactive Windows users, GCM is easier because it can manage sign-in and token storage.

**Step 1 – Open token settings:**

[https://github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens)

**Step 2 – Create a fine-grained token:**

1. Select **Generate new token** under Fine-grained personal access tokens.
2. Give the token a descriptive name.
3. Set an expiry date.
4. Select the resource owner.
5. Restrict repository access to the specific repository or repositories required.
6. Select only the permissions needed.

For ordinary Git push/pull to a selected repository, the Contents permission is generally the key permission: read access is needed to fetch/clone private repository content, and write access is needed to push. Metadata read access is normally granted as a baseline permission. Organization policies may impose additional approval requirements.

**Step 3 – Generate and store the token securely:**

Generate the token and copy it when GitHub displays it. Store it in a secure password manager. GitHub does not show the complete token again after leaving the page.

**Step 4 – Use the token for HTTPS Git:**

When Git prompts for credentials:

- Username: your GitHub username.
- Password: paste the PAT, not your GitHub account password.

Do not put the PAT directly into a remote URL, PowerShell command, README, script, or source file. Avoid screenshots that expose the token.

**Step 5 – Verify:**

```powershell
git fetch
git push
```

If an old or incorrect credential is being reused, update or remove the relevant GitHub entry through Windows Credential Manager, then retry and authenticate again. Do not share the token with anyone.

### 7.3 SSH authentication

SSH uses a public/private key pair. The private key stays on your computer; the public key is added to GitHub.

**Step 1 – Check for existing keys:**

```powershell
Get-ChildItem "$HOME\.ssh"
```

Look for a matching pair such as `id_ed25519` and `id_ed25519.pub`. Do not overwrite an existing key unless you understand which services use it.

**Step 2 – Generate a key if needed:**

```powershell
ssh-keygen -t ed25519 -C "your-email@example.com"
```

Press Enter to accept the default file path, or specify another path. Set a passphrase when prompted for extra protection.

- `id_ed25519` is the private key. Never share it.
- `id_ed25519.pub` is the public key. This is the one you upload to GitHub.

**Step 3 – Enable the Windows OpenSSH Authentication Agent:**

Open PowerShell as Administrator:

```powershell
Get-Service ssh-agent
Set-Service -Name ssh-agent -StartupType Automatic
Start-Service ssh-agent
```

If your organization manages Windows services, follow its endpoint policy instead of changing service settings yourself.

**Step 4 – Add the private key to the agent:**

In a normal PowerShell window:

```powershell
ssh-add "$HOME\.ssh\id_ed25519"
ssh-add -l
```

Enter the key passphrase if requested.

**Step 5 – Copy the public key:**

```powershell
Get-Content "$HOME\.ssh\id_ed25519.pub" | Set-Clipboard
```

**Step 6 – Add the public key to GitHub:**

1. Open GitHub and select your profile picture → **Settings**.
2. Select **SSH and GPG keys**.
3. Select **New SSH key**.
4. Enter a descriptive title, such as `Windows Development Machine`.
5. Choose **Authentication Key**.
6. Paste the public key and select **Add SSH key**.

Settings page: [https://github.com/settings/keys](https://github.com/settings/keys)

**Step 7 – Test the SSH connection:**

```powershell
ssh -T git@github.com
```

On the first connection, SSH may ask whether to trust GitHub's host key. Verify the fingerprint against GitHub's official published fingerprints before accepting it. A successful test displays a message saying you authenticated successfully, but GitHub does not provide shell access. That message is expected.

**Step 8 – Change an existing remote from HTTPS to SSH if desired:**

```powershell
git remote set-url origin git@github.com:USERNAME/REPOSITORY.git
git remote -v
```

**Step 9 – Test repository access:**

```powershell
git fetch
git push
```

### 7.4 Authentication comparison

| Method | How it works | Good starting use |
|---|---|---|
| HTTPS + GCM | Browser sign-in and secure credential management | Recommended for most interactive beginners |
| HTTPS + PAT | Token supplied as the HTTPS password and stored securely by a credential manager | Token-based or restricted automation scenarios |
| SSH | Public/private key authentication | Developers who prefer SSH remotes |

**Important distinction:** Signing in to GitHub inside VS Code enables GitHub-related features and extensions. It does not always configure command-line Git authentication. Git operations in the terminal use the credential helper or SSH configuration associated with the repository remote.

## 8. Branching and merging

Branches let you develop features separately from the main branch.

```powershell
# List local branches
git branch

# Create a branch
git branch feature-login

# Switch to a branch
git switch feature-login

# Create and switch in one command
git switch -c feature-login

# Switch to main and merge the feature branch
git switch main
git merge feature-login

# Delete a merged local branch
git branch -d feature-login

# Delete a remote branch
git push origin --delete feature-login
```

A typical feature workflow is: create a branch, make and commit changes, push the branch, open a Pull Request, review it, and merge it into the target branch.

## 9. Undo changes safely

```powershell
# Discard unstaged changes in a file
git restore filename.txt

# Remove a file from staging but keep its working-directory changes
git restore --staged filename.txt

# Undo the latest commit but keep changes staged
git reset --soft HEAD~1

# Undo the latest commit and keep changes in the working directory, unstaged
git reset HEAD~1

# Create a new commit that reverses an earlier commit
git revert COMMIT_ID
```

Be careful with `git reset --hard`: it discards tracked working-directory changes and can cause data loss. Prefer `git revert` when undoing a commit that has already been shared with others because it records a new reversing commit instead of rewriting shared history.

## 10. Use `.gitignore`

Create a file named `.gitignore` in the repository root. Example:

```gitignore
# Environment and secrets
.env
.env.*
!.env.example

# Python
__pycache__/
*.pyc
venv/
.venv/

# Node.js
node_modules/

# Terraform
.terraform/
*.tfstate
*.tfstate.*

# Logs
*.log
```

A `.gitignore` rule affects untracked files. If a file is already tracked, remove it from the index while keeping the local file:

```powershell
git rm --cached filename
```

Never commit real credentials, private keys, PATs, or environment files containing secrets.

## 11. Git in Visual Studio Code

### 11.1 Open a project folder first

1. Start Visual Studio Code.
2. Select **File → Open Folder**.
3. Browse to your project directory, for example `C:\Users\YourName\Documents\GitHub\MyProject`.
4. Select the folder and confirm.
5. The project files appear in the Explorer view on the left.

Git actions in VS Code apply to the opened workspace/repository. If you open an individual file without opening its project folder, the experience may be limited.

### 11.2 Where is Source Control?

The **Activity Bar** is the vertical strip of icons on the far left of the VS Code window. Source Control is the branch-shaped icon in that strip, usually below Explorer and Search.

Open it using any of these methods:

- Click the branch-shaped **Source Control** icon on the left Activity Bar.
- Press `Ctrl + Shift + G`.
- Select **View → Source Control** from the top menu.
- Press `Ctrl + Shift + P`, search for `Git: Focus on Source Control View`, and select it.

If the Activity Bar is hidden, enable it from **View → Appearance → Activity Bar** (the exact menu grouping can vary by VS Code version). You can also use the keyboard shortcut or Command Palette.

### 11.3 Initialize a repository in VS Code

1. Open your project folder.
2. Open Source Control.
3. If the folder is not already a Git repository, select **Initialize Repository**.
4. VS Code runs the equivalent of `git init`.

```powershell
git init
```

If the folder is already a repository, VS Code normally detects it automatically and shows its changes.

### 11.4 Understand the Source Control view

The Source Control view commonly includes:

| UI element | What it means |
|---|---|
| Changes | Modified, deleted, or untracked files not yet staged |
| `+` beside a file | Stage that file |
| Staged Changes | Files selected for the next commit |
| `-` beside a staged file | Unstage that file |
| Commit message box | Enter a description of the commit |
| Commit button | Create a local commit from staged changes |
| `...` menu | Additional actions such as Pull, Push, Fetch, and branch operations |

The precise layout and available buttons can vary slightly between VS Code versions and installed extensions.

### 11.5 Stage files

1. Edit or create a file, such as `index.html`.
2. Open Source Control. The file appears under **Changes**.
3. Hover over the file and select the `+` icon to stage it.
4. To stage all changes, select the `+` beside the Changes heading.
5. The staged file appears under **Staged Changes**.

Equivalent commands:

```powershell
git add index.html
git add .
```

### 11.6 Commit changes

1. Enter a meaningful message in the message box at the top of the Source Control view.
2. Example: `Add initial project files`.
3. Select **Commit**.

Equivalent command:

```powershell
git commit -m "Add initial project files"
```

A commit is saved to the local repository. It is not uploaded to GitHub until you push it.

### 11.7 View file differences

1. Under **Changes** or **Staged Changes**, select a file.
2. VS Code opens a diff editor.
3. Review the original and modified content side by side.
4. Added and removed lines are highlighted.

Equivalent commands:

```powershell
git diff
git diff --staged
```

### 11.8 Create and switch branches

The current branch is normally displayed in the bottom-left area of the VS Code Status Bar.

1. Select the branch name in the Status Bar.
2. Choose **Create new branch**.
3. Enter a name such as `feature-login` and press Enter.
4. VS Code creates the branch and switches to it.

Equivalent command:

```powershell
git switch -c feature-login
```

To switch branches, select the branch name in the Status Bar and choose an existing branch.

### 11.9 Push changes to GitHub

After committing:

1. Open Source Control.
2. Select the `...` menu.
3. Choose **Push** (or **Push to...** if prompted).
4. If this is the first push of a new branch, VS Code may offer **Publish Branch**. Select it to publish the branch to the configured remote.

Equivalent commands:

```powershell
git push -u origin main
# For a new feature branch:
git push -u origin feature-login
```

If authentication is required, follow the configured GCM browser sign-in or SSH setup.

### 11.10 Pull changes from GitHub

1. Open Source Control.
2. Select the `...` menu.
3. Choose **Pull**.

Equivalent command:

```powershell
git pull
```

Pull integrates remote changes into the current branch. Check that you are on the intended branch before pulling.

### 11.11 Clone a GitHub repository in VS Code

1. Copy the repository URL from GitHub using the **Code** button.
2. Open VS Code.
3. Press `Ctrl + Shift + P`.
4. Search for and select `Git: Clone`.
5. Paste the repository URL.
6. Select a local destination folder.
7. When cloning finishes, choose **Open** to open the repository.

### 11.12 Sign in to GitHub from VS Code

1. In VS Code, select the **Accounts/Profile** icon, usually near the bottom of the Activity Bar.
2. Choose **Sign in with GitHub** if shown.
3. A browser window opens. Sign in to GitHub.
4. Review and authorize the VS Code sign-in request.
5. Return to VS Code and confirm the account appears in the Accounts menu.

This sign-in is useful for GitHub integrations such as the GitHub Pull Requests extension. Remember that command-line Git authentication is separately handled by GCM, PAT-based credentials, or SSH.

### 11.13 Useful VS Code extensions

These are optional; basic Git support is built in.

| Extension | Use |
|---|---|
| GitLens | Commit history, blame, and repository insights |
| Git Graph | Visualize branches and commits |
| GitHub Pull Requests | Review and manage GitHub Pull Requests from VS Code |

Find extensions in the VS Code Extensions view or at [https://marketplace.visualstudio.com/vscode](https://marketplace.visualstudio.com/vscode).

### 11.14 VS Code quick reference

| Task | Where to find it |
|---|---|
| Open Source Control | Activity Bar → branch icon, or `Ctrl + Shift + G` |
| Initialize Git | Source Control → Initialize Repository |
| Stage one file | `+` beside the file under Changes |
| Stage all files | `+` beside Changes |
| Unstage a file | `-` beside the file under Staged Changes |
| Commit | Message box → Commit |
| View a diff | Select a changed file |
| Create/switch branch | Branch name in bottom-left Status Bar |
| Push | Source Control → `...` → Push |
| Pull | Source Control → `...` → Pull |
| Clone | Command Palette → `Git: Clone` |

## 12. Collaborate using Pull Requests

A common team workflow is:

1. Clone the repository.
2. Create a feature branch.
3. Make changes and test them.
4. Stage and commit the changes.
5. Push the feature branch to GitHub.
6. Open a Pull Request (PR) from the feature branch into the target branch.
7. Ask teammates to review the changes.
8. Address feedback with additional commits and pushes.
9. Merge the Pull Request after required reviews and checks pass.
10. Update the local main branch.

Example:

```powershell
git clone https://github.com/USERNAME/PROJECT.git
cd PROJECT
git switch -c feature/add-login
# Make and test your changes
git add .
git commit -m "Add login functionality"
git push -u origin feature/add-login
```

Then open GitHub in a browser, navigate to the repository, and create a Pull Request. After it is merged:

```powershell
git switch main
git pull origin main
```

## 13. Hands-on project

### Objective

Create a local project in VS Code, initialize Git, publish it to GitHub, create a feature branch, and complete a Pull Request workflow.

**Step 1 – Create a project folder:**

```powershell
mkdir Git-GitHub-Lab
cd Git-GitHub-Lab
code .
```

**Step 2 – Initialize Git:**

```powershell
git init
git branch -M main
```

**Step 3 – Create sample files:**

```powershell
New-Item README.md
New-Item index.html
New-Item .gitignore
```

Add a short description to `README.md` and simple HTML content to `index.html`.

**Step 4 – Review, stage, and commit:**

```powershell
git status
git add .
git status
git commit -m "Initial project setup"
```

**Step 5 – Create an empty GitHub repository:**

Create a repository named `Git-GitHub-Lab` on GitHub. For this exercise, leave the options to initialize it with a README, license, or `.gitignore` unchecked because those files already exist locally.

**Step 6 – Add the remote and push:**

```powershell
git remote add origin https://github.com/USERNAME/Git-GitHub-Lab.git
git remote -v
git push -u origin main
```

Complete the GCM browser sign-in if prompted, or use the authentication method configured for the remote.

**Step 7 – Create a feature branch and make a change:**

```powershell
git switch -c feature/update-readme
```

Edit `README.md`, then:

```powershell
git add README.md
git commit -m "Update project documentation"
git push -u origin feature/update-readme
```

**Step 8 – Create a Pull Request:**

Open the repository on GitHub, choose the option to compare and create a Pull Request, review the changes, and create the PR.

**Step 9 – Merge and synchronize:**

After the PR is merged:

```powershell
git switch main
git pull origin main
```

**Expected outcome:** A local repository connected to GitHub, with a main branch, a feature branch, commits, a remote push, and a completed Pull Request.

## 14. Troubleshooting

| Problem | What to check or try |
|---|---|
| `git` is not recognized | Install Git for Windows, reopen PowerShell, and check PATH. |
| `code` is not recognized | Open VS Code from Start, or configure its command-line PATH integration. |
| Authentication failed | Check the remote URL, credential helper, token validity, SSH key, and repository permissions. |
| `remote origin already exists` | Run `git remote -v`; use `git remote set-url origin URL` if the URL needs changing. |
| Push rejected / non-fast-forward | Fetch and inspect remote changes; integrate them with `git pull --rebase` or an appropriate merge, resolve conflicts, then push. |
| Nothing to commit | Run `git status`; there may be no changes or files may be ignored. |
| Merge conflict | Open the conflicted files, resolve the markers, test, stage the resolved files, and complete the merge/rebase. |
| Branch not found | Run `git branch -a` and check spelling or whether the remote branch has been fetched. |
| Repository not found | Check the repository URL, account, and access permissions. |
| VS Code does not show Source Control | Open the project folder, verify Git is installed, and check that the Activity Bar is visible. |

For a rejected push, do not immediately force-push. First understand why the remote contains commits that your local branch does not have.

## 15. Best practices

1. Commit regularly with clear, meaningful messages.
2. Use feature branches for isolated changes.
3. Review `git status` and diffs before committing.
4. Keep commits focused on one logical change.
5. Pull or fetch remote updates regularly.
6. Use Pull Requests for team review.
7. Maintain a useful `.gitignore`.
8. Never commit secrets, passwords, PATs, or private keys.
9. Avoid force-pushing to shared branches unless the team workflow explicitly allows it.
10. Keep a clear README in every repository.

Example commit messages:

```text
Initial project setup
Add Kubernetes deployment manifests
Fix application configuration
Update project documentation
Improve error handling
```

## 16. Official learning resources

### Git

- [Git official website](https://git-scm.com/)
- [Git documentation](https://git-scm.com/doc)
- [Git reference](https://git-scm.com/docs)
- [Pro Git book](https://git-scm.com/book/en/v2)

### GitHub

- [GitHub documentation](https://docs.github.com/)
- [GitHub Skills](https://skills.github.com/)
- [GitHub getting started](https://docs.github.com/en/get-started)
- [GitHub SSH key documentation](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)
- [GitHub personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)

### Visual Studio Code

- [VS Code website](https://code.visualstudio.com/)
- [VS Code source control documentation](https://code.visualstudio.com/docs/sourcecontrol/overview)
- [VS Code integrated terminal](https://code.visualstudio.com/docs/terminal/basics)
