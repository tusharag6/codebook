---
sidebar_position: 1
---
# Git

**Git** records the history of your project, so you can go back, work on several things, and work with others.

## Three places

```
Working folder  --git add-->  Staging area  --git commit-->  Repository
```

## Everyday commands

```bash
git init                      # new repository
git clone <url>               # copy an existing one
git status                    # what changed?
git diff                      # unstaged changes
git add app.js                # stage a file
git commit -m "Add order API" # save a snapshot
git log --oneline             # history
```

## Branches

```bash
git switch -c feat/login   # create and move to a branch
git switch main            # go back
git merge feat/login       # bring its commits into the current branch
git branch -d feat/login   # delete it once merged
```

## Working with a remote

```bash
git pull                             # get and merge others' work
git push -u origin feat/login        # publish your branch
```

Then open a **pull request** so the change can be reviewed.

## Merge conflicts

Git stops when both sides changed the same lines:

```
<<<<<<< HEAD
const price = 20;
=======
const price = 25;
>>>>>>> feat/login
```

Edit the file to what it should be, remove the markers, then `git add` it and `git commit`. `git merge --abort` gives up. Commit or stash your work **before** merging, or abort may not be able to restore it.

## Undoing

| Situation | Command |
| :--- | :--- |
| Unstage a file | `git restore --staged app.js` |
| Throw away **unstaged** edits to a file (**can't undo**) | `git restore app.js` |
| Undo a commit that is already pushed | `git revert <hash>` |
| Undo the last local commit, keep the changes | `git reset --soft HEAD~1` |
| Put work aside | `git stash`, later `git stash pop` |
| Find a "lost" commit | `git reflog` |

## Rebase

`git rebase main` replays your commits on top of `main` for a straight history. It **rewrites commits**, so don't rebase a branch others are using.

## `.gitignore`

```
node_modules/
.env*
!.env.example
dist/
```

> [!WARNING]
> A secret that was committed stays in history even after you delete the file. **Change the secret** first.

## Good commits

- One logical change each.
- A message that says what and why: `Fix crash when cart is empty`.
