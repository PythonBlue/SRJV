import os
import sys
import shutil
import argparse

import DPCM
import ROMImport
import ROMScramble

os.chdir(os.path.dirname(os.path.abspath(__file__)))

Folder = ""
FinalFile = ""
VerboseMode = False
PatchImport = False
DryRun = False
if len(sys.argv) > 1:
    parser = argparse.ArgumentParser()
    parser.add_argument('-i', '--input', type=str, default='input', help='Input folder')
    parser.add_argument('-o', '--output', type=str, default='Final', help='Output filename')
    parser.add_argument('-p', '--patches', action='store_true', help='Import patches')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose mode')
    parser.add_argument('-n', '--dry-run', action='store_true', help='Validate and encode without writing the final .bin file')
    args = parser.parse_args()
    Folder = args.input
    outBase = os.path.splitext(args.output)[0]
    if os.path.basename(outBase) == "Result":
        FinalFile = os.path.join(os.path.dirname(outBase), "Final.bin")
    else:
        FinalFile = outBase + ".bin"
    PatchImport = args.patches
    VerboseMode = args.verbose
    DryRun = args.dry_run
else:
    Folder = input("Enter the name of the relative folder to import into a ROM image: ")
    FinalFile = input("Enter the name of the resulting filename: ")
    outBase = os.path.splitext(FinalFile)[0]
    if os.path.basename(outBase) == "Result":
        FinalFile = os.path.join(os.path.dirname(outBase), "Final.bin")
    else:
        FinalFile = outBase + ".bin"
    PatchImportStr = input("Import Patches? (Y if yes) ")
    if PatchImportStr == "y" or PatchImportStr == "Y":
        PatchImport = True
    VerboseModeStr = input("Verbose Mode? (Y if yes) ")
    if VerboseModeStr == "y" or VerboseModeStr == "Y":
        VerboseMode = True


pathDiv = "/"
if sys.platform == "win32":
    pathDiv = "\\"

tmpDir = "tmp"
if os.path.exists(tmpDir):
    shutil.rmtree(tmpDir)
shutil.copytree(Folder, tmpDir)
for path, dirc, files in os.walk(tmpDir):
    for name in sorted(files):
        if name.endswith(".wav"):
            shutil.copy(Folder + pathDiv + name, tmpDir + pathDiv + name)
        
ROMImport.run(tmpDir, PatchImport, VerboseMode)
if not DryRun:
    outDir = os.path.dirname(FinalFile)
    if outDir:
        os.makedirs(outDir, exist_ok=True)
    ROMScramble.run("Result.bin", FinalFile)

#os.remove("sampleList.txt")
os.remove("SampleTable.bin")
os.remove("MultiTable.bin")
shutil.rmtree(tmpDir)
print("Done!")
