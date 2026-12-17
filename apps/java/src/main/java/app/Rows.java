package app;

import java.lang.management.BufferPoolMXBean;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.lang.management.MemoryPoolMXBean;
import java.lang.management.MemoryType;
import java.util.Locale;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.locks.LockSupport;

/**
 * One CSV row a second from inside the JVM, printed just after the full second it describes (the run driver merges it
 * into run.csv as app_* columns; scripts/run/README.md). Memory in MiB.
 *   heap_used_peak     highest heap use seen in the second (looked at every 10 ms)
 *   heap_committed     heap memory the JVM holds from the system
 *   nonheap_used / _committed   the JVM's own pools outside the heap: class data (metaspace) and compiled code
 *   metaspace, code_cache       the two parts of that
 *   direct             buffers outside the heap (network)
 *   threads            live Java threads (Tomcat starts more under load)
 *   gc_*               ZGC's minor and major cleanups and its pauses, counted since the start
 *   requests           answered since the start
 * Thread stacks, the GC's own data and other native memory are not in these pools: they are in the pod's memory
 * (run.csv mem_current_mib) minus heap_committed.
 */
final class Rows {
    static final long MIB = 1024 * 1024;
    static final AtomicLong requests = new AtomicLong();
    private static volatile long heapPeak;

    static void start() {
        Thread peak = new Thread(Rows::watchPeak, "rows-peak");
        peak.setDaemon(true);
        peak.start();
        Thread rows = new Thread(Rows::print, "rows");
        rows.setDaemon(true);
        rows.start();
    }

    private static void watchPeak() {
        var memory = ManagementFactory.getMemoryMXBean();
        while (true) {
            heapPeak = Math.max(heapPeak, memory.getHeapMemoryUsage().getUsed());
            LockSupport.parkNanos(10_000_000);
        }
    }

    private static void print() {
        var memory = ManagementFactory.getMemoryMXBean();
        var threads = ManagementFactory.getThreadMXBean();
        System.out.println("time,cpus,heap_used_peak_mib,heap_committed_mib,nonheap_used_mib,nonheap_committed_mib,metaspace_mib,"
            + "code_cache_mib,direct_mib,threads,gc_minor_cycles,gc_major_cycles,gc_pauses,gc_pause_ms,requests");
        while (true) {
            try {
                Thread.sleep(1000 - System.currentTimeMillis() % 1000);
            } catch (InterruptedException e) {
                return;
            }
            long time = System.currentTimeMillis() / 1000;
            long peak = heapPeak;
            heapPeak = 0;
            var heap = memory.getHeapMemoryUsage();
            var nonHeap = memory.getNonHeapMemoryUsage();
            long metaspace = 0, codeCache = 0, direct = 0, minor = 0, major = 0, pauses = 0, pauseMs = 0;
            for (MemoryPoolMXBean pool : ManagementFactory.getMemoryPoolMXBeans()) {
                if (pool.getType() != MemoryType.NON_HEAP) continue;
                if (pool.getName().equals("Metaspace")) metaspace = pool.getUsage().getUsed();
                if (pool.getName().startsWith("CodeHeap")) codeCache += pool.getUsage().getUsed();
            }
            for (BufferPoolMXBean pool : ManagementFactory.getPlatformMXBeans(BufferPoolMXBean.class))
                if (pool.getName().equals("direct")) direct = pool.getMemoryUsed();
            for (GarbageCollectorMXBean gc : ManagementFactory.getGarbageCollectorMXBeans()) {
                switch (gc.getName()) {
                    case "ZGC Minor Cycles" -> minor = gc.getCollectionCount();
                    case "ZGC Major Cycles" -> major = gc.getCollectionCount();
                    case "ZGC Minor Pauses", "ZGC Major Pauses" -> {
                        pauses += gc.getCollectionCount();
                        pauseMs += gc.getCollectionTime();
                    }
                    default -> { }
                }
            }
            System.out.println(String.format(Locale.ROOT, "%d,%d,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%d,%d,%d,%d,%d,%d",
                time, Runtime.getRuntime().availableProcessors(), mib(peak), mib(heap.getCommitted()), mib(nonHeap.getUsed()),
                mib(nonHeap.getCommitted()), mib(metaspace), mib(codeCache), mib(direct), threads.getThreadCount(),
                minor, major, pauses, pauseMs, requests.get()));
        }
    }

    private static double mib(long bytes) {
        return (double) bytes / MIB;
    }
}
