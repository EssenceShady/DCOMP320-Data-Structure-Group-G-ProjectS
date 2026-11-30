# GitHub steps (one person does this, the rest are added as collaborators)

1. Create a new repository on github.com, for example `DCOMP320-Final-Project`. Do not add a README there (we already have one).
2. Open a terminal in the project folder and run:

```
git init
git add .
git commit -m "Initial commit: DCOMP320 final project"
git branch -M main
git remote add origin https://github.com/<username>/DCOMP320-Final-Project.git
git push -u origin main
```

3. Add the lecturer: Repository > Settings > Collaborators > Add people > Amandus Benjamin Coker (ask him for his GitHub username).
4. Add your group mates the same way so each member can commit.
5. Each member should make at least one commit of their own part (shows individual contribution).
6. Take screenshots S11 and S12 for the report (repository page and collaborator list).
7. Paste the repository link in the red line in Section 1.1 (Introduction) of the report, so the lecturer finds the repository straight away.

Tip: keep commit messages short and clear, for example `Add Huffman encode and decode`.
