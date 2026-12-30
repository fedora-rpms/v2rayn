SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.ONESHELL:

package_dir := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
outdir ?= $(CURDIR)

.PHONY: srpm
srpm:
	@spec_file="$(or $(strip $(spec)),$(package_dir)/v2rayn.spec)"
	if [[ -d "$$spec_file" ]]; then spec_file="$$spec_file/v2rayn.spec"; fi
	spec_file=$$(realpath -e -- "$$spec_file")
	mkdir -p -- "$(outdir)"
	output=$$(realpath -- "$(outdir)")
	for tool in rpmbuild rpmspec curl python3 tar gzip; do
	    if ! command -v "$$tool" >/dev/null; then
	        dnf -y install rpm-build /usr/bin/curl python3 tar gzip ca-certificates
	        break
	    fi
	done

	work=$$(mktemp -d)
	trap 'rm -rf -- "$$work"' EXIT
	cd "$$work"
	cp "$(package_dir)"/{v2rayn.desktop,v2rayn-fedora.patch,nuget-licenses.py} .
	rpmspec -P "$$spec_file" > expanded.spec
	python3 -B "$(package_dir)/.copr/fetch.py" expanded.spec
	tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
	    -cf - nuget bin | gzip -n -1 > v2rayn-offline.tar.gz
	rpmbuild -bs --define "_topdir $$work" --define "_sourcedir $$work" \
	    --define "_srcrpmdir $$output" "$$spec_file"
