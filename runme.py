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
DebugMode = False
PatchImport = False
if len(sys.argv) > 1:
    parser = argparse.ArgumentParser()
    parser.add_argument('input', type=str, default='input', help='Input folder')
    parser.add_argument('output', type=str, default='Final', help='Output filename')
    parser.add_argument('-p', '--patches', action='store_true', help='Import patches')
    parser.add_argument('-d', '--debug', action='store_true', help='Debug mode')
    args = parser.parse_args()
    Folder = args.input
    if args.output.split('.')[0] == "Result":
        FinalFile = "Final.bin"
    else:
        FinalFile = args.output.split('.')[0] + ".bin"
    PatchImport = args.patches
    DebugMode = args.debug
else:
    Folder = input("Enter the name of the relative folder to import into a ROM image: ")
    FinalFile = input("Enter the name of the resulting filename: ")
    if FinalFile.split('.')[0] == "Result":
        FinalFile = "Final.bin"
    else:
        FinalFile = FinalFile.split('.')[0] + ".bin"
    PatchImportStr = input("Import Patches? (Y if yes) ")
    if PatchImportStr == "y" or PatchImportStr == "Y":
        PatchImport = True
    DebugModeStr = input("Debug Mode? (Y if yes) ")
    if DebugModeStr == "y" or DebugModeStr == "Y":
        DebugMode = True


pathDiv = "/"
if sys.platform == "win32":
    pathDiv = "\\"

tmpDir = "tmp"
if os.path.exists(tmpDir): shutil.rmtree(tmpDir)
if os.path.exists("SampleTable.bin"): os.remove("SampleTable.bin")
if os.path.exists("MultiTable.bin"): os.remove("MultiTable.bin")
shutil.copytree(Folder, tmpDir)
for path, dirc, files in os.walk(tmpDir):
    for name in sorted(files):
        if name.endswith(".wav"):
            shutil.copy(Folder + pathDiv + name, tmpDir + pathDiv + name)
        
ROMImport.run(tmpDir, PatchImport, DebugMode)
if DebugMode == False: 
    ROMScramble.run("Result.bin", FinalFile)
    os.remove("SampleTable.bin")
    os.remove("MultiTable.bin")
    shutil.rmtree(tmpDir)
print("Done!")
