"""
BRUTHA as a Windows Service (optional advanced mode)
Run with: python brutha_service.py install
"""

import servicemanager
import socket
import sys
import win32event
import win32service
import win32serviceutil

class BRUTHAService(win32serviceutil.ServiceFramework):
    _svc_name_ = "BRUTHA"
    _svc_display_name_ = "BRUTHA Agent"
    _svc_description_ = "Windows-native Hermes/BRUTHA AI Agent"

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        self.main()

    def main(self):
        # Placeholder for full agent loop
        import time
        while True:
            time.sleep(60)

if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(BRUTHAService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(BRUTHAService)