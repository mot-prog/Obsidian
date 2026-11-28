#!/bin/bash
# Sync the Obsidian vault (parent) + its Polytech submodule with GitHub.
# Pull both, then ask before committing+pushing. Extracted from my old
# Personal/sync.sh.md note. Run from anywhere (paths are script-relative).

cd "$(dirname "$0")/.." || exit 1

SUBMODULE_PATH="Polytech"
SUBMODULE_BRANCH="main"
DEFAULT_MSG_SUB="Polytech Update"
DEFAULT_MSG_PARENT="Obsidian Update"

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${CYAN}=== Start of the synchronisation Obsidian/Polytech ===${NC}"

# [1/4] Pull parent
echo -e "${YELLOW}[1/4] Update of PARENT folder (Obsidian)...${NC}"
git pull || { echo -e "${RED}Error pulling the parent. Check connexion or conflicts.${NC}"; exit 1; }

# [2/4] Pull submodule (fix the "detached HEAD" submodules love)
echo -e "${YELLOW}[2/4] Update of the submodule ($SUBMODULE_PATH)...${NC}"
if [ -d "$SUBMODULE_PATH" ]; then
    cd "$SUBMODULE_PATH" || exit
    echo " -> Checkout to branch '$SUBMODULE_BRANCH'..."
    git checkout "$SUBMODULE_BRANCH" 2>/dev/null
    echo " -> pull..."
    git pull origin "$SUBMODULE_BRANCH"
    cd ..
else
    echo -e "${RED}Error: the submodule $SUBMODULE_PATH doesn't exist!${NC}"; exit 1
fi

# [3/4] Push — submodule first, then parent (updates the submodule pointer)
echo -e "${CYAN}------------------------------------------------${NC}"
read -r -p "Do you want to push local files? [Y/n] " response
response=${response:-Y}
echo
if [[ ! "$response" =~ ^[Yy]$ ]]; then
    echo -e "${GREEN}Done (local updates only).${NC}"; exit 0
fi

cd "$SUBMODULE_PATH" || exit
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}[$SUBMODULE_PATH] was modified.${NC}"
    read -r -p " -> Commit message [$DEFAULT_MSG_SUB]: " MSG_SUB
    MSG_SUB=${MSG_SUB:-$DEFAULT_MSG_SUB}
    git add .
    git commit -m "$MSG_SUB" --quiet
    echo " -> Push to GitHub..."
    git push origin "$SUBMODULE_BRANCH" --quiet
    echo -e "${GREEN} -> Success!${NC}"
else
    echo -e "${CYAN}[$SUBMODULE_PATH] Nothing to push (clean).${NC}"
fi
cd ..

if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}[Obsidian global] was modified (notes and/or submodule pointer).${NC}"
    read -r -p " -> Commit message [$DEFAULT_MSG_PARENT]: " MSG_PARENT
    MSG_PARENT=${MSG_PARENT:-$DEFAULT_MSG_PARENT}
    git add .
    git commit -m "$MSG_PARENT" --quiet
    echo " -> Push..."
    git push --quiet
    echo -e "${GREEN} -> Success!${NC}"
else
    echo -e "${CYAN}[Obsidian global] Nothing to push (clean).${NC}"
fi

echo -e "${CYAN}=== All is synchronised! ===${NC}"
