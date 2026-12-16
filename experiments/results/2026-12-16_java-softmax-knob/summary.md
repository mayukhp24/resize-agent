Values are from 5 s after each change to the next change: heap peak is the highest, the rest are the last sample (GC per minute is the average). MiB unless stated.

| Phase | Pod limit | JVM sees (CPUs, memory) | `-Xmx` | Knob | Heap peak | Heap committed | Container memory | of which shmem / anon | GC cycles/min |
|---|---|---|---|---|---|---|---|---|---|
| start_512 | 1024 | 1, 1024 | 2048 | 512 | 458 | 458 | 495 | 458 / 33 | 34 |
| knob_256 | 1024 | 1, 1024 | 2048 | 256 | 210 | 326 | 364 | 326 / 34 | 90 |
| knob_512 | 1024 | 1, 1024 | 2048 | 512 | 454 | 454 | 495 | 454 / 36 | 33 |
| resize_up | 2048 | 2, 2048 | 2048 | 512 | 454 | 454 | 496 | 454 / 36 | 35 |
| knob_1536 | 2048 | 2, 2048 | 2048 | 1536 | 1426 | 1426 | 1472 | 1426 / 36 | 10 |
| resize_down | 2048 | 2, 2048 | 2048 | 1536 | 1426 | 1426 | 1472 | 1426 / 36 | 7 |
| knob_512_again | 2048 | 2, 2048 | 2048 | 512 | 462 | 914 | 958 | 914 / 36 | 33 |
| limit_1024 | 1024 | 1, 1024 | 2048 | 512 | 454 | 546 | 595 | 546 / 43 | 32 |

Knob lowered to waiting resize applied: 24 s

- PASS: Knob lowered live: heap peak stays under 256 MiB
- PASS: '384m' is read as 384 bytes, without an error
- PASS: A value above -Xmx is rejected
- PASS: After the resize up the JVM sees 2 CPUs and 2048 MiB
- PASS: ...but the heap stays under the old 512 MiB knob
- PASS: Knob raised after the resize: heap grows past the old 1 GiB limit, stays under 1536 MiB
- PASS: Resize down waits while Java uses more than the new limit
- PASS: Lowering the knob lets the waiting resize finish
- PASS: Same container, no restarts, no OOM kill
