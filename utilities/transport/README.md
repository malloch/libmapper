# Libmapper Transport Utility

`Transport` is a small graphical utility for exploring and interacting with [timed maps](). It publishes two signals:

- `elapsed`: the elapsed time since the transport started running. This signal is [instanced](../../doc/understanding_instances/understanding_instances.md) and only active while the transport is running.
- `period`: the period to use for calculating time in bars and beats

## Dependencies:

- Python3
- [PySide6](https://pypi.org/project/PySide6/)
- [libmapper bindings for Python](https://pypi.org/project/libmapper/) version>=2.7

## Launching the utility

Transport can be started from the command line by running:

~~~bash
python3 transport.py
~~~

If you wish to specify a non-default network interface it can be passed as a command-line argument:

~~~bash
python3 transport.py -i lo0
~~~

## Using the Graphical Interface

![Screnshot of the transport GUI](./images/screenshot.png)

The application will open a window (pictured above) with the following elements:

- a titlebar showing information about the app status - when launched it will display "Registering device..." for ~2 seconds until registration with the libmapper graph is complete, at which time it will switch to showing the registered name and network interface in use.
- a numerical display showing the elapsed time in minutes/seconds/fractions
- a numerical display showing the elapsed time in bars/beats/16ths
- a triangular "play" button – pressing this button will start the transport; pressing it while it is already running will reset the `start` time
- a square "stop" button – pressing this button will stop the transport if it is running; otherwise it will zero the time displays and mark the `start` time as ready for reset
- a spinbox for setting tempo in beats-per-minute
- a tempo "TAP" button - pressing this button repeatedly will estimate the new period from inter-tap intervals.

If the spinbox is not focused, playing/pausing can also be toggled by pressing the `SPACE` bar on your keyboard.

## Development Roadmap / To Do List

- add editor for time signature
- add count-in
- add signals for bars, beats, fractions
- explore integration/interfacing with Ableton Link
- explore looping
