# Rapport PFE - LaTeX

## Structure

```
rapport_pfe/
├── main.tex          # Fichier principal (page de garde + structure)
├── logos/            # Mettez ici les 3 logos PNG
│   ├── tamayouz.png  # Logo Tamayouz Center
│   ├── fsa.png       # Logo Faculté des Sciences Agadir
│   └── uiz.png       # Logo Université Ibn Zohr
└── README.md
```

## Personnalisation rapide

Ouvrez `main.tex` et modifiez les variables en haut du fichier :

```latex
\newcommand{\monMaster}{Data Science et Intelligence Artificielle}
\newcommand{\monTitre}{Système MLOps de Surveillance des Risques Psychosociaux}
\newcommand{\monNom}{NOM Prénom}
\newcommand{\dateSoutenance}{XX / XX / 2026}
\newcommand{\presidentJury}{Pr. Nom Prenom}
\newcommand{\examinateurJury}{Pr. Nom Prenom}
\newcommand{\encadrantJury}{Pr. Nom Prenom}
```

## Compilation

### Option 1 : Overleaf (recommandé, en ligne)
1. Allez sur https://www.overleaf.com
2. Créez un compte (gratuit)
3. New Project → Upload Project → Upload `rapport_pfe.zip`
4. Cliquez sur **Recompile**

### Option 2 : Localement avec MiKTeX (Windows)
1. Installez MiKTeX : https://miktex.org/download
2. Dans le dossier `rapport_pfe/`, exécutez :
   ```bash
   pdflatex main.tex
   pdflatex main.tex   # 2 fois pour la table des matières
   ```

### Option 3 : VS Code + extension LaTeX Workshop
1. Installez l'extension "LaTeX Workshop"
2. Ouvrez `main.tex`
3. Ctrl+Alt+B pour compiler

## Logos

Si vous n'avez pas encore les logos, vous pouvez :
- Soit les télécharger depuis le site de votre faculté
- Soit commenter temporairement les `\includegraphics` dans la page de garde
