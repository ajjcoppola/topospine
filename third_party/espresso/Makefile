CC ?= cc
CFLAGS ?= -O3 -std=c11 -pthread -Wall -Wno-deprecated-declarations -Iutility
LDFLAGS ?= -pthread -lm

UTIL_SRCS := utility/cpu_time.c utility/prtime.c utility/strsav.c
ESP_SRCS := $(wildcard espresso/*.c)
ALL_SRCS := $(UTIL_SRCS) $(ESP_SRCS)

build: build/espresso build/horn_geo

build/espresso: $(ALL_SRCS)
	mkdir -p build
	$(CC) $(CFLAGS) $(ALL_SRCS) -o build/espresso $(LDFLAGS)

build/horn_geo: tools/horn_geo.c
	mkdir -p build
	$(CC) -O3 -std=c11 -pthread -Wall tools/horn_geo.c -o build/horn_geo -pthread -lm

tsan: $(ALL_SRCS)
	mkdir -p build
	$(CC) -O1 -g -std=c11 -pthread -fsanitize=thread -Iutility $(ALL_SRCS) -o build/espresso-tsan $(LDFLAGS)

asan: $(ALL_SRCS)
	mkdir -p build
	$(CC) -O1 -g -std=c11 -pthread -fsanitize=address,undefined -Iutility $(ALL_SRCS) -o build/espresso-asan $(LDFLAGS)

test: build/espresso
	./test.sh

clean:
	rm -rf CMakeCache.txt CMakeFiles/ build/ cmake_install.cmake test_results_*.txt

.PHONY: build tsan asan test clean
