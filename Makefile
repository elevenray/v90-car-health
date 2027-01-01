# The build is the kit's: kit/app.mk has the targets (make, make test, make run, make dist).
# make KIT=../sensus-kit   with a kit that is being changed, instead of the pinned one
KIT ?= kit
include $(KIT)/app.mk

# the logic is written and tested in src/; the page needs it beside main.qml
pkg: qml/Health.js qml/Samples.js
qml/%.js: src/%.js
	cp $< $@
# only the page, in this computer's Qt: needs uv, but no Linux, clang or lld. The program is not built, so this is no `make test`
page: qml/Health.js qml/Samples.js
	rm -rf build/page && mkdir -p build/page/qml
	cp $(KIT)/qml/*.qml build/page/qml/ && cp -r qml build/page/
	cp icons/*.png LICENSE THIRD-PARTY.md build/page/ && echo none > build/page/$(PROGRAM).exe
	python3 $(KIT)/tools/ihu-manifest.py app.conf build/page
	KIT=$(abspath $(KIT)) uv run --no-project --python 3.13 --with PySide6-Essentials tests/run.py build/page build/test page words
.PHONY: page
