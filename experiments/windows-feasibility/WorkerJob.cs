using System;
using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;
using Microsoft.Win32.SafeHandles;

namespace GuideMeSmoke {
    // If the controller is closed from the console, Windows also tears down the
    // UIA child. It has no permission to start a read until assignment succeeds.
    internal sealed class WorkerJob : SafeHandleZeroOrMinusOneIsInvalid {
        WorkerJob() : base(true) {}
        [StructLayout(LayoutKind.Sequential)]
        struct Basic {
            public long ProcessTime, JobTime;
            public uint Flags;
            public UIntPtr Min,Max;
            public uint Active;
            public UIntPtr Affinity;
            public uint Priority,Scheduling;
        }
        [StructLayout(LayoutKind.Sequential)]
        struct Limits {
            public Basic Basic;
            public ulong ReadOps,WriteOps,OtherOps,ReadBytes,WriteBytes,OtherBytes;
            public UIntPtr ProcessMemory,JobMemory,PeakProcessMemory,PeakJobMemory;
        }
        [DllImport("kernel32.dll",SetLastError=true)] static extern WorkerJob CreateJobObject(IntPtr attributes,string name);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool SetInformationJobObject(WorkerJob job,int kind,ref Limits limits,int size);
        [DllImport("kernel32.dll",SetLastError=true)] static extern bool AssignProcessToJobObject(WorkerJob job,IntPtr process);
        [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
        protected override bool ReleaseHandle() { return CloseHandle(handle); }
        internal static WorkerJob Attach(Process worker) {
            var job=CreateJobObject(IntPtr.Zero,null);
            var limits=new Limits();
            limits.Basic.Flags=0x2000; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if (job.IsInvalid || !SetInformationJobObject(job,9,ref limits,Marshal.SizeOf(typeof(Limits))) ||
                !AssignProcessToJobObject(job,worker.Handle)) {
                int error=Marshal.GetLastWin32Error();
                job.Dispose();
                throw new Win32Exception(error);
            }
            return job;
        }
    }
}
