<h1><img src="art/logo.svg" alt="bluthund" width="360"></h1>

Finds any file on a Windows drive at once and shows what takes the space. Written in [Blood](https://blood-lang.org).

![Finding files and looking at what takes the space](art/demo.gif)

It reads the file table (MFT) of an NTFS drive directly instead of walking through the folders. After the first start it only looks at what changed since, with the journal that Windows keeps of each drive.

## Use

`bluthund-window.exe` is the window. It asks for administrator rights, since Windows lets only administrators read a drive's file table.

- **Search**: type any parts of the name, in any order. The newest files come first. Double-click opens, right-click shows the file in its folder.
- **Disk usage**: what each folder takes, largest first. Double-click goes inside, Esc goes back.

`bluthund.exe` does the same in a terminal that was started as administrator:

```
bluthund C:                 the largest folders and files
bluthund C: invoice pdf     the files whose names have all the words
bluthund C: .mp4 > list.txt all of them, as bytes, tab, path
bluthund --again C: .mp4    reads the whole file table again
```

## Speed

Drive C: of a laptop with 1,976,473 names on it, whose file table has 1.8 GB. From the start of the program to the result, to find `invoice`:

| | Time |
|---|---|
| bluthund, every later start | 0.19 s |
| bluthund, first start | 4.4 s |
| `dir /s`, fastest run | 30.2 s |
| `dir /s`, slowest run | 136.7 s |

All find the same 20 files. The first start reads the whole file table and saves the list. A later start loads that list and looks at the files that changed since, which were 5 here. It takes longer when more has changed, and right after Windows has started, when the list isn't in memory yet.

When the list is there:

| | Time |
|---|---|
| Search `invoice`, 20 hits | 6.4 ms |
| Search `.dll`, 75,370 hits | 6.0 ms |
| Search `e`, 1,358,343 hits | 16.7 ms |
| Add up the sizes of all folders | 45 ms |

Medians of 10 runs, 5 for the folders, and 9 runs of `dir`, on 27 December 2026. Intel i7-11800H, 16 GB RAM, WD SN540 NVMe SSD, Windows 11 Pro 26100. `tests/bench.cmd` measures it on your drive C:.

## What it writes

Only the saved list, in `C:\Program Files\bluthund data`, about 100 bytes for each file. It has the names of all files in it, so only administrators can open it. Delete the folder whenever you like, then the next start reads everything again.

## Limits

- Only NTFS drives with a letter, and the window shows only C:.
- What another system changes on the drive, like Linux on the same computer, is only seen after "Read again".
- Capital and small letters are the same for Latin, Greek and Cyrillic only.
- The processor needs AVX2.

## Build

Needs Blood 0.0.25, Clang, lld and the Visual Studio Build Tools, see Blood's [Windows guide](https://github.com/anomalyco/blood/blob/dev/docs/windows-bootstrap.md).

```
blood build -o bluthund.exe
blood build bluthund.window.main -o bluthund-window.exe
blood test
```

`tests/journal.cmd` changes files on drive C: and compares the list with what Windows says. `tests/volume.py` compares it with a real NTFS volume and then damages that. It needs Linux, root and ntfs-3g.

## License

[MIT](LICENSE)
