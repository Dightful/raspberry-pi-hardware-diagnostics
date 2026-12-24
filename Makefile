CC = gcc
CPPFLAGS ?=
CFLAGS = -std=c11 -Wall -Wextra -Werror
LDFLAGS ?=
LDLIBS ?=
PYTHON = python3

TARGET = build/diagnostics

.PHONY: all test clean

all: $(TARGET)

$(TARGET): diagnostics.c | build
	$(CC) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) -o $@ $< $(LDLIBS)

build:
	mkdir -p $@

test: $(TARGET)
	DIAGNOSTICS_BINARY="$(CURDIR)/$(TARGET)" $(PYTHON) -m unittest discover -s tests -v

clean:
	rm -f $(TARGET)
	rmdir build 2>/dev/null || true
