#!/usr/bin/env python

import sys, os
from PySide6 import QtGui, QtWidgets, QtCore
import netifaces # a library to find available network interfaces

try:
    import libmapper as mpr
except:
    try:
        # Try the "bindings/python" directory, relative to the location of this
        # program, which is where it should be if the module has not been installed.
        sys.path.append(
                        os.path.join(os.path.join(os.getcwd(),
                                                  os.path.dirname(sys.argv[0])),
                                     '../../bindings/python'))
        import libmapper as mpr
    except:
        print('Error importing libmapper module.')
        sys.exit(1)

numsliders = 4

playing_icon_path = os.getcwd() + '/images/playing_icon.png'
paused_icon_path = os.getcwd() + '/images/paused_icon.png'
stop_icon_path = os.getcwd() + '/images/stop_icon.png'

"""
To add
- pre-play/anacrusis box (start offset)
- something about looping?
- test synced to Ableton Loop
"""

class PlayPauseButton(QtWidgets.QPushButton):
    def __init__(self):
        super(PlayPauseButton, self).__init__()

        self.setStyleSheet(" background-color:transparent; border-style:none; border-width:1px;")
        self.setIcon(QtGui.QIcon(paused_icon_path))
        self.setIconSize(QtCore.QSize(60, 60))

    def setState(self, value):
        if value:
            self.setIcon(QtGui.QIcon(playing_icon_path))
        else:
            self.setIcon(QtGui.QIcon(paused_icon_path))

class StopButton(QtWidgets.QPushButton):
    def __init__(self):
        super(StopButton, self).__init__()

        self.setStyleSheet(" background-color:transparent; border-style:none; border-width:1px;")
        self.setIcon(QtGui.QIcon(stop_icon_path))
        self.setIconSize(QtCore.QSize(60, 60))

class gui(QtWidgets.QMainWindow):
    def __init__(self, ifaceName):
        super(gui, self).__init__()
        self.setGeometry(300, 300, 600, 100)
        self.setWindowTitle('Registering device...')

        self.dev = mpr.Device('Transport')
        if ifaceName != '':
            print('trying to connect to iface: ', ifaceName)
            self.dev.graph().set_interface(ifaceName)

        self.period_sig = self.dev.add_signal(mpr.Signal.Direction.INCOMING, "period",
                                              1, mpr.Type.FLOAT, None, 1, 2000, None,
                                              lambda s, e, i, v, t: self.update_period_ms(v * 1000))
        self.elapsed_sig = self.dev.add_signal(mpr.Signal.Direction.INCOMING, "elapsed",
                                               1, mpr.Type.FLOAT, None, -10, 10, 1,
                                               lambda s, e, i, v, t: self.update_elapsed(e, v, t))

        self.ready = False
        self.setEnabled(False)

        self.timeLabel = QtWidgets.QLabel("<pre>000:00:00</pre>")
        font = self.timeLabel.font()
        font.setPointSize(24)
        self.timeLabel.setFont(font)

        self.beatsLabel = QtWidgets.QLabel("<pre>  1. 1. 1</pre>")
        font = self.timeLabel.font()
        font.setPointSize(24)
        self.beatsLabel.setFont(font)

        self.playPauseButton = PlayPauseButton()
        self.playPauseButton.clicked.connect(lambda: self.play())

        self.stopButton = StopButton()
        self.stopButton.clicked.connect(lambda: self.stop())

        self.period = 0.6

        self.bpm_spinbox = QtWidgets.QSpinBox(self)
        self.bpm_spinbox.setRange(1, 500)
        self.bpm_spinbox.setValue(100)
        self.bpm_spinbox.setSuffix(' BPM')
        self.bpm_spinbox.setFont(font)
        self.bpm_spinbox.setFocusPolicy(QtCore.Qt.ClickFocus)
        self.bpm_spinbox.valueChanged.connect(self.update_bpm)

        self.period_spinbox = QtWidgets.QSpinBox(self)
        self.period_spinbox.setRange(10, 6000)
        self.period_spinbox.setValue(600)
        self.period_spinbox.setSuffix(' ms')
        self.period_spinbox.setFont(font)
        self.period_spinbox.setFocusPolicy(QtCore.Qt.ClickFocus)
        self.period_spinbox.valueChanged.connect(self.update_period_ms)

        tapButton = QtWidgets.QPushButton(self)
        tapButton.setText("TAP")
        tapButton.setFixedWidth(60)
        tapButton.setFixedHeight(68)
        tapButton.clicked.connect(self.tap)

        grid = QtWidgets.QGridLayout()
        grid.setSpacing(10)

        grid.addWidget(self.timeLabel, 0, 0, QtCore.Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.beatsLabel, 1, 0, QtCore.Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.playPauseButton, 0, 2, 2, 1, QtCore.Qt.AlignmentFlag.AlignRight)
        grid.addWidget(self.stopButton, 0, 3, 2, 1, QtCore.Qt.AlignmentFlag.AlignLeft)
        grid.addWidget(self.bpm_spinbox, 0, 4, QtCore.Qt.AlignmentFlag.AlignLeft)
        grid.addWidget(tapButton, 0, 5, 2, 1)
        grid.addWidget(self.period_spinbox, 1, 4, QtCore.Qt.AlignmentFlag.AlignLeft)

        grid.setColumnStretch(0, 0)

        centralWidget = QtWidgets.QWidget()
        centralWidget.setLayout(grid)
        self.setCentralWidget(centralWidget)

        self.timer = QtCore.QBasicTimer()
        self.timer.start(25, self)

        self.startOffset = 0
        self.startTime = mpr.Time()
        self.stopTime = mpr.Time()
        self.lastTap = mpr.Time(0)

        self.playing = False
        self.stopped = True
        self.counter = 0

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == QtCore.Qt.Key.Key_Space:
            event.accept()
            if self.playing:
                self.stop()
            else:
                self.play()
        else:
            # Pass unhandled keys to the parent class
            super().keyPressEvent(event)

    def timerEvent(self, event):
        if event.timerId() == self.timer.timerId():
            self.dev.poll(10)
            if not self.ready and self.dev.get_is_ready():
                self.ready = True
                self.setEnabled(True)
                name = self.dev[mpr.Property.NAME]
                iface = self.dev.graph().interface
                self.setWindowTitle(f"{name} connected on interface {iface}")
            self.counter -= 1
            if self.playing:
                now = mpr.Time()
                elapsed = (now - self.startTime).get_double()

                if self.counter <= 0:
                    self.elapsed_sig.Instance(0).set_value(elapsed)
                    self.period_sig.set_value(self.period)
                    self.counter = 10

                minutes = (int)(elapsed / 60)
                seconds = (int)(elapsed % 60)
                milliseconds = (int)(elapsed % 1 * 100)
                self.timeLabel.setText(f"<pre>{minutes:03d}:{seconds:02d}:{milliseconds:02d}</pre>")

                beats = (int)(elapsed / self.period)
                frac = (int)(((elapsed / self.period) - beats) * 4) + 1
                bars = (int)(beats / 4) + 1
                beats = (beats % 4) + 1
                self.beatsLabel.setText(f"<pre>{bars:>3d}.{beats:>2d}.{frac:>2d}</pre>")
            elif self.counter <= 0:
                self.period_sig.set_value(self.period)
                self.counter = 10

        else:
            QtGui.QFrame.timerEvent(self, event)

    def unfocus_spinbox(self):
        self.bpm_spinbox.clearFocus()
        line_edit = self.bpm_spinbox.findChild(QtWidgets.QLineEdit)
        if line_edit:
            line_edit.clearFocus()
        self.period_spinbox.clearFocus()
        line_edit = self.period_spinbox.findChild(QtWidgets.QLineEdit)
        if line_edit:
            line_edit.clearFocus()

    def play(self):
        self.unfocus_spinbox()
        if self.playing is True:
            # reset start time
            self.startTime.now()
        else:
            # play
            if self.stopped is True:
                # set start time to NOW
                self.startTime.now()
            else:
                # need to recalculate offset
                now = mpr.Time()
                elapsed = now - self.stopTime
                self.startTime += elapsed.get_double()
                # consider adding MPR_TIME as accepted type for set_value()
            self.stopped = False
            self.playing = True
            self.playPauseButton.setState(True)

    def stop(self):
        self.unfocus_spinbox()
        if self.playing is True:
            self.stopTime.now()
            self.elapsed_sig.Instance(0).release()
            self.playPauseButton.setState(False)
        else:
            # reset time label
            self.stopped = True
            self.timeLabel.setText("<pre>000:00:00</pre>")
            self.beatsLabel.setText("<pre>  1. 1. 1</pre>")
        self.playing = False
        self.counter = 0

    def update_elapsed(self, event, elapsed, then):
        if event == mpr.Object.Event.UPSTREAM_RELEASE:
            if self.playing:
                self.stop()
        elif event == mpr.Object.Event.DOWNSTREAM_RELEASE:
            print("ignoring downstream release")
        elif elapsed is not None:
            # timestamp is local translation of remote estimate of signal time
            self.startTime = then - elapsed
            if not self.playing:
                self.stopped = False
                self.playing = True
                self.playPauseButton.setState(True)

    def update_period_ms(self, value):
        if value is None:
            if self.playing:
                self.stop()
        else:
            # convert to seconds
            value *= 0.001
            if value > 0 and value != self.period:
                if self.playing:
                    now = mpr.Time()
                    normalized_beats = (now - self.startTime).get_double() / self.period
                    self.period = value
                    self.startTime = now - normalized_beats * self.period
                else:
                    self.period = value
                self.bpm_spinbox.setValue(round(60. / value))

    def update_bpm(self, value):
        if value <= 0 or value == self.period:
            return
        self.update_period_ms(60000. / value)
        self.period_spinbox.setValue(self.period * 1000)

    def tap(self):
        now = mpr.Time()
        elapsed = (now - self.lastTap).get_double()
        self.lastTap = now
        if elapsed > 10:
            return
        # use an exponential moving average to smooth period update
        self.update_period_ms((elapsed * 0.5 + self.period * 0.5) * 1000)

        if self.playing:
            # also need to bump phase
            elapsed = (now - self.startTime).get_double()
            phase = (elapsed % self.period)
            if phase >= (self.period * 0.5):
                # next beat is closer
                self.startTime -= (self.period - phase)
            else:
                # last beat is closer
                self.startTime += phase * 0.99

    def remove_dev(self):
        print('unregistering with libmapper graph...')
        self.dev.free()

def get_interfaces():
    location = netifaces.AF_INET    # A computer specific integer for internet addresses
    numInterfaces = netifaces.interfaces() # A list of all possible interfaces
    interfaces = []
    for i in numInterfaces:
        addrs = netifaces.ifaddresses(i)
        if location in addrs:       # Test to see if the interface is actually connected
            if 'win32' in sys.platform:
                ifaceName = win32_get_name_from_guid(i)
                if ifaceName != "":
                    interfaces.append(ifaceName)
            else:
                interfaces.append(i)
    return interfaces

app = QtWidgets.QApplication(sys.argv)

parser = QtCore.QCommandLineParser()
parser.addHelpOption()

iface_opt = QtCore.QCommandLineOption(
    "i",
    "Use the specified network interface, one of: " + ', '.join(get_interfaces()),
    "iface"
)
parser.addOption(iface_opt)
parser.process(app)
ifaceName = parser.value(iface_opt)

gui = gui(ifaceName)

import atexit
atexit.register(gui.remove_dev)

gui.show()
sys.exit(app.exec())
