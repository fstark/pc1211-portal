# The checks of the repository.
#
#   make check   every test, the fingerprints, the links
#
# The 8085 version against pc1211's specification (ext/pc1211): the
# numeric core and the language against its Python reference, the
# machine layer through its machine tests and side by side with its C
# version; the PC-1211 disk, booted on portal's emulator (ext/portal),
# whose built-in copy must be this repository's (fingerprint.py). The
# Portal's boot ROM is required (ext/portal/roms): without it the Portal
# tests would be skipped and the check would pass having tested nothing.
# asl is built first, in ext/portal (its emulator/i8085/build-asl.sh).

PY ?= python3
ASL = ext/portal/emulator/i8085/asl/bin/asl
IMPL8085 = $(CURDIR)/impl8085.py
export PORTAL_REQUIRE_ROM = 1

.PHONY: check asl

check: asl
	$(PY) math/test_core.py
	$(PY) basic/test_basic.py --strict
	PC1211_IMPL=$(IMPL8085) $(PY) ext/pc1211/machine/test_machine.py
	PC1211_IMPL=$(IMPL8085) $(PY) ext/pc1211/machine/test_tape.py Tape.test_load_and_run
	$(PY) machine/c_side_by_side.py 200
	$(PY) portal/test_portal.py
	$(PY) fingerprint.py
	$(PY) ext/pc1211/tools/links.py .

asl:
	@test -x $(ASL) || ext/portal/emulator/i8085/build-asl.sh
