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

## Limits

- Only NTFS drives with a letter.
- Every start reads the file table again.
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
