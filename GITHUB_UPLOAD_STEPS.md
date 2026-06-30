# GitHub Upload Steps

This project folder is already clean and committed locally.

## Option 1: Upload Through GitHub Website

1. Go to https://github.com/new
2. Create a public repository named `kenya-tanzania-wdi-analysis`.
3. Do not add a README, `.gitignore`, or license on GitHub because this folder already has project files.
4. Open the new empty repository and choose "uploading an existing file".
5. Upload everything inside this folder:
   - `analysis/`
   - `data/`
   - `images/`
   - `presentation/`
   - `reports/`
   - `.gitignore`
   - `README.md`
   - `LINKEDIN_POST.md`
   - `requirements.txt`
6. Commit the uploaded files on GitHub.
7. Copy the repository URL and replace `[ADD YOUR REPOSITORY LINK]` in `LINKEDIN_POST.md`.

## Option 2: Push From Command Line

Install and log into GitHub CLI, then run these commands from this folder:

```bash
gh auth login
gh repo create kenya-tanzania-wdi-analysis --public --source=. --remote=origin --push
```

If you create the repository manually first, use:

```bash
git remote add origin https://github.com/YOUR_USERNAME/kenya-tanzania-wdi-analysis.git
git branch -M main
git push -u origin main
```
