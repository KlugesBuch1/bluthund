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

Drive C: of a laptop with 1,975,990 names on it:

| | bluthund | `dir /s` |
|---|---|---|
| Find `invoice`, from start to end | 5.8 s | 33.8 s |
| The same, first run | 8.6 s | 136.7 s |

Both find the same number of files, 20. Nearly all of bluthund's time goes into reading the file table. What comes after that:

| | Time |
|---|---|
| Search `invoice`, 20 hits | 6.7 ms |
| Search `.dll`, 75,315 hits | 6.6 ms |
| Search `e`, 1,358,019 hits | 16.8 ms |
| Add up the sizes of all folders | 44 ms |

Medians of 10 runs, 5 for the folders and 3 for `dir`, on 27 December 2026. Intel i7-11800H, 16 GB RAM, WD SN540 NVMe SSD, Windows 11 Pro 26100, with other programs open. `tests/bench.cmd` measures it on your drive C:.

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
