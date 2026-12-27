# Bluthund

Finds any file on a Windows drive at once and shows what takes the space. Written in [Blood](https://blood-lang.org).

It reads the file table (MFT) of an NTFS drive directly instead of walking through the folders. It only reads and never writes to the drive.

Early work: a command line for now, a window comes next.

## Use

Open a terminal as administrator, since Windows lets only administrators read a drive's file table.

```
bluthund C:                 the largest folders and files
bluthund C: invoice pdf     the files whose names have all the words
bluthund C: .mp4 > list.txt all of them, as bytes, tab, path
```

## Speed

Drive C: of a laptop with 1,976,276 names on it, whose file table has 1.8 GB:

| Find `invoice` | Time |
|---|---|
| bluthund | 4.3 s |
| `dir /s`, fastest run | 30.2 s |
| `dir /s`, slowest run | 136.7 s |

Both find 20 files. Nearly all of bluthund's time goes into reading the file table, which that drive delivers in 3.5 s at best. What comes after that:

| | Time |
|---|---|
| Search `invoice`, 20 hits | 6.5 ms |
| Search `.dll`, 75,315 hits | 6.6 ms |
| Search `e`, 1,358,019 hits | 16.8 ms |
| Add up the sizes of all folders | 44 ms |

Medians of 10 runs, 5 for the folders, and 6 runs of `dir`, on 27 December 2026. Intel i7-11800H, 16 GB RAM, WD SN540 NVMe SSD, Windows 11 Pro 26100. `tests/bench.cmd` measures it on your drive C:.

## Limits

- Only NTFS drives with a letter.
- Every start reads the file table again, which takes seconds on a large drive.
- Capital and small letters are the same for Latin, Greek and Cyrillic only.
- The processor needs AVX2.

## Build

Needs Blood 0.0.25, Clang, lld and the Visual Studio Build Tools, see Blood's [Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md).

```
blood build -o bluthund.exe
blood test
```

`tests/volume.py` compares the result with a real NTFS volume and then damages it. It needs Linux, root and ntfs-3g.

## License

[MIT](LICENSE)
