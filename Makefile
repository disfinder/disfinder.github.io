.PHONY: server note article post show shrink-images-install shrink-images shrink-images-dry shrink-images-all

# Allow overriding the date from the command line: `make post DATE=2026/04/07 NAME=...`
DATE ?= $(shell date "+%Y/%m/%d")

# static/ is never touched by the image script, and neither are links to it.
# Exclude more with EXCLUDE, e.g. `make shrink-images-all EXCLUDE="content/ru content/ua/posts/LJ"`
SHRINK = uv run --project scripts/shrink_images scripts/shrink_images/main.py \
	--exclude static $(foreach p,$(EXCLUDE),--exclude $(p))
# Shared by shrink-images-dry and shrink-images-all, so the real run reuses the dry run's encodes
SHRINK_CACHE ?= $(or $(TMPDIR),/tmp/)shrink-images-cache

server:
	hugo server

note:
	@test $(NAME) || ( echo "Please set NAME for note"; exit 1)
	hugo new content docs/notes/$(NAME)/index.md

article:
	@test $(NAME) || ( echo "Please set NAME for article"; exit 1)
	hugo new content docs/articles/$(NAME)/index.md

post:
	@test $(NAME) || ( echo "Please set NAME for article"; exit 1)
#	hugo new content content/en/posts/$(DATE)/$(NAME)/index.md
	hugo new content posts/$(DATE)/$(NAME)/index.md
#	hugo new content posts/$(shell date "+%Y/%m/%d")/$(NAME)/index.md --editor code
show:
	gh workflow view 80602993

# Install the image script's dependencies and enable the pre-commit hook that shrinks staged images
shrink-images-install:
	uv sync --project scripts/shrink_images
	git config core.hooksPath .githooks

# Shrink new/changed images (per git status). Options via ARGS, e.g. `make shrink-images ARGS="-n content/ua/posts/2026"`
shrink-images:
	$(SHRINK) $(ARGS)

# Report what shrinking all tracked images would do, without changing anything
shrink-images-dry:
	$(SHRINK) -n --tracked --cache "$(SHRINK_CACHE)" content

# Shrink all tracked images
shrink-images-all:
	$(SHRINK) --tracked --cache "$(SHRINK_CACHE)" content
