#include <stdio.h>
#include <string.h>

int main(int argc, char *argv[])
{
	const char *path =
		"/sys/class/leds/interview-led/brightness";
	
	if (argc != 2 ||
		(strcmp(argv[1], "on") != 0 &&
		 strcmp(argv[1], "off") != 0)) {
		fprintf(stderr, "Usage: %s on|off\n", argv[0]);
		return 1;
	}

	FILE *led = fopen(path, "w");

	if (led == NULL) {
		perror("Cannot open LED interface");
		return 1;
	}

	if (fprintf(led, "%d\n", strcmp(argv[1], "on") == 0) < 0) {
		perror("Cannot write LED stete");
		fclose(led);
		return 1;
	}

	if (fclose(led) != 0) {
		perror("Cannot close LED interface");
                return 1;
	}

	return 0;
}
