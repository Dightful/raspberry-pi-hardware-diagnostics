# Raspberry Pi LED Diagnostics

A small embedded Linux project that exercises a red LED from a Raspberry Pi and provides repeatable software checks from a laptop development workflow.

The C application writes to a Linux LED brightness interface. The laptop can run the program on the Pi through an SSH terminal. Python tests use a temporary file to simulate the LED interface, and Jenkins builds and tests changes automatically.

## What it checks

- The C program can open and write to its configured LED interface.
- The output can be switched on, switched off and blinked.
- The self-test runs an on/off cycle followed by three flashes and leaves the output off on successful completion.
- Automated tests check command handling, invalid inputs, missing interfaces and the final simulated LED state.

**Limitations:** The software cannot detect whether the physical LED actually lights. Observe it during the self-test to verify the LED, resistor and wiring. The simulated tests do not measure GPIO voltage or prove the laptop-to-Pi connection.

## Hardware

- Raspberry Pi with a configured Linux LED interface
- Adafruit T-Cobbler Plus and breadboard
- Red LED, current-limiting resistor and jumper wires
- Laptop and Ethernet cable for the development connection

### Circuit schematic

![Red LED series circuit](docs/red-led-schematic.svg)

The diagram shows the intended active-high circuit using BCM GPIO17 (physical pin 11), a 330 Ω resistor and ground (physical pin 9). Confirm the actual LED configuration and wiring match before applying power. GPIO uses 3.3 V logic. The LED anode faces the resistor and the cathode connects to ground. The resistor limits current. Disconnect power before changing wiring.

### Breadboard prototype

![Earlier breadboard prototype](docs/breadboard-prototype.jpg)

This earlier prototype photo also shows a green LED. The current application and schematic cover the red LED only. Replace this photo with a clear picture of the final red-only circuit when available.

## Build and run

On the Pi, from the project directory, run

```bash
make
sudo ./build/diagnostics self-test
sudo ./build/diagnostics on
sudo ./build/diagnostics off
sudo ./build/diagnostics blink 3
```

The default interface is `/sys/class/leds/interview-led/brightness`. The Pi must already have the corresponding LED configured. If it is absent, the program reports an error. The `DIAGNOSTICS_LED_PATH` environment variable can select a different brightness file for testing.

## Automated testing

```bash
make test
```

The Python `unittest.TestCase` class groups tests and shares setup and cleanup through inheritance. Each test uses a temporary brightness file. The self-test checks completion and the final off state. Visual inspection is still required to verify the flashes on hardware.

## Continuous integration

The Jenkins pipeline in `Jenkinsfile` checks out the source, builds with the Makefile and runs the Python tests. Successful builds archive the executable. Feature branches and pull requests allow changes to be reviewed and checked before merging.

## Engineering notes

- C uses file I/O, return codes, input validation and timed output to interact with Linux.
- Python uses object-oriented test classes derived from `unittest.TestCase`.
- The Makefile builds the C program and runs repeatable tests.
- A deliberately failing CI test was used to observe a failed Jenkins build. The expectation was then corrected on the demonstration branch.
- The hardware check and software tests provide complementary evidence. The physical LED requires human observation.

## Schematics and datasheets

- [Raspberry Pi B+ reduced schematics](https://pip-assets.raspberrypi.com/categories/576-raspberry-pi-model-b/documents/RP-008353-DS-1-raspberry-pi-b-plus-reduced-schematics.pdf)
- [Raspberry Pi GPIO documentation](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html)
- [Project LED schematic](docs/red-led-schematic.svg)

The LED manufacturer and part number are unconfirmed. Use the actual component datasheet to check forward voltage and current ratings before changing the circuit.
