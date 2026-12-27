#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static const char *led_path =
    "/sys/class/leds/interview-led/brightness";

static int set_led(int on)
{
    FILE *led = fopen(led_path, "w");
    if (led == NULL) {
        perror("Cannot open LED interface");
        return 1;
    }

    if (fprintf(led, "%d\n", on) < 0) {
        perror("Cannot write LED state");
        fclose(led);
        return 1;
    }
    if (fclose(led) != 0) {
        perror("Cannot close LED interface");
        return 1;
    }
    return 0;
}

static int pause_half_second(void)
{
    struct timespec delay = {0, 500000000L};
    while (nanosleep(&delay, &delay) != 0) {
        if (errno != EINTR) {
            perror("Cannot wait between LED changes");
            return 1;
        }
    }
    return 0;
}

static int blink_led(long count)
{
    for (long i = 0; i < count; ++i) {
        if (set_led(1) != 0)
            return 1;
        if (pause_half_second() != 0) {
            set_led(0);
            return 1;
        }
        if (set_led(0) != 0)
            return 1;
        if (pause_half_second() != 0)
            return 1;
    }
    return 0;
}

int main(int argc, char *argv[])
{
    const char *override = getenv("DIAGNOSTICS_LED_PATH");
    if (override != NULL && *override != '\0')
        led_path = override;

    if (argc == 2 && strcmp(argv[1], "self-test") == 0)
    {
        if (set_led(1) != 0)
            return 1;
        if (pause_half_second() != 0) {
            set_led(0);
            return 1;
        }
        if (set_led(0) != 0 || pause_half_second() != 0)
            return 1;
        if (blink_led(3) != 0)
            return 1;
        puts("LED output sequence completed. Verify the LED visually.");
        return 0;
    }

    if (argc == 2 && strcmp(argv[1], "on") == 0)
        return set_led(1);
    if (argc == 2 && strcmp(argv[1], "off") == 0)
        return set_led(0);

    if (argc == 3 && strcmp(argv[1], "blink") == 0) {
        char *end = NULL;
        errno = 0;
        long count = strtol(argv[2], &end, 10);
        if (errno != 0 || end == argv[2] || *end != '\0' ||
            count < 1 || count > 100) {
            fprintf(stderr, "Blink count must be an integer from 1 to 100.\n");
            return 1;
        }

        return blink_led(count);
    }

    fprintf(stderr, "Usage: %s on|off|blink COUNT|self-test\n", argv[0]);
    return 1;
}
