# `make` with no target lists the targets: each one is documented by its `## ` comment.
.DEFAULT_GOAL := help
.PHONY: help server note article post show shrink-images-install shrink-images shrink-images-dry shrink-images-all

# Allow overriding the date from the command line: `make post DATE=2026/04/07 NAME=...`
DATE ?= $(shell date "+%Y/%m/%d")

# static/ is never touched by the image script, and neither are links to it.
# Exclude more with EXCLUDE, e.g. `make shrink-images-all EXCLUDE="content/ru content/ua/posts/LJ"`
SHRINK = uv run --project scripts/shrink_images scripts/shrink_images/main.py \
	--exclude static $(foreach p,$(EXCLUDE),--exclude $(p))
# Shared by shrink-images-dry and shrink-images-all, so the real run reuses the dry run's encodes
SHRINK_CACHE ?= $(or $(TMPDIR),/tmp/)shrink-images-cache

help: ## List the targets and what they do
	@sed -n -E 's/^([a-zA-Z0-9_-]+):.*## (.*)$$/\1|\2/p' $(MAKEFILE_LIST) | awk -F'|' '{ printf "  %-22s %s\n", $$1, $$2 }'

server: ## Run the Hugo dev server
	hugo server

note: ## New note: make note NAME=...
	@test -n "$(NAME)" || { echo "Please set NAME for note" >&2; exit 1; }
	hugo new content docs/notes/$(NAME)/index.md

article: ## New article: make article NAME=...
	@test -n "$(NAME)" || { echo "Please set NAME for article" >&2; exit 1; }
	hugo new content docs/articles/$(NAME)/index.md

post: ## New post for today: make post NAME=... [DATE=YYYY/MM/DD]
	@test -n "$(NAME)" || { echo "Please set NAME for post" >&2; exit 1; }
#	hugo new content content/en/posts/$(DATE)/$(NAME)/index.md
	hugo new content posts/$(DATE)/$(NAME)/index.md
#	hugo new content posts/$(shell date "+%Y/%m/%d")/$(NAME)/index.md --editor code

show: ## Show the GitHub Pages deploy workflow and its recent runs
	gh workflow view 80602993

shrink-images-install: ## Install the image script's dependencies and enable the pre-commit hook
	uv sync --project scripts/shrink_images
	git config core.hooksPath .githooks

shrink-images: ## Shrink new/changed images (per git status); options via ARGS="-n path ..."
	$(SHRINK) $(ARGS)

shrink-images-dry: ## Report what shrinking all tracked images would do, without changing anything
	$(SHRINK) -n --tracked --cache "$(SHRINK_CACHE)" content

shrink-images-all: ## Shrink all tracked images; skip more paths with EXCLUDE="path ..."
	$(SHRINK) --tracked --cache "$(SHRINK_CACHE)" content
