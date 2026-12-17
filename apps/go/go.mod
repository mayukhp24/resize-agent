module testapp

// Must be 1.25 or newer: for older versions Go switches off following the pod's CPU limit, even when built with Go 1.27 (D-015).
go 1.27
