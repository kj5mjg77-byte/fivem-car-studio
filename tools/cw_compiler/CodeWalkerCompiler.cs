// FiveM Car Studio — CodeWalker XML -> Binary (.yft / .ytd) Compiler Helper
// Uses CodeWalker.Core.dll (installed with CodeWalker on Windows) to convert:
//   *.yft.xml -> *.yft
//   *.ytd.xml -> *.ytd
//
// Build (requires .NET SDK on Windows):
//   dotnet build -c Release -p:CodeWalkerDir="C:\CodeWalker"
// Usage:
//   CodeWalkerCompiler.exe "<stream_folder>" "<codewalker_dir>"

using System;
using System.IO;
using CodeWalker.GameFiles;

namespace FiveMCarStudio.Compiler
{
    internal class Program
    {
        static int Main(string[] args)
        {
            if (args.Length < 1)
            {
                Console.WriteLine("Usage: CodeWalkerCompiler <stream_dir>");
                return 1;
            }

            string streamDir = args[0];
            if (!Directory.Exists(streamDir))
            {
                Console.WriteLine($"[ERROR] Directory not found: {streamDir}");
                return 2;
            }

            int compiled = 0;

            foreach (var xmlPath in Directory.GetFiles(streamDir, "*.ytd.xml"))
            {
                try
                {
                    Console.WriteLine($"[YTD] Compiling {Path.GetFileName(xmlPath)}...");
                    string texFolder = Path.Combine(streamDir, Path.GetFileNameWithoutExtension(Path.GetFileNameWithoutExtension(xmlPath)));
                    var xmlDoc = new System.Xml.XmlDocument();
                    xmlDoc.Load(xmlPath);
                    YtdFile ytd = XmlYtd.GetYtd(xmlDoc, texFolder);
                    byte[] data = ytd.Save();
                    string outPath = xmlPath.Substring(0, xmlPath.Length - 4); // strip .xml
                    File.WriteAllBytes(outPath, data);
                    Console.WriteLine($"[OK] Wrote {outPath} ({data.Length} bytes)");
                    compiled++;
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[ERROR] YTD compile failed for {xmlPath}: {ex.Message}");
                }
            }

            foreach (var xmlPath in Directory.GetFiles(streamDir, "*.yft.xml"))
            {
                try
                {
                    Console.WriteLine($"[YFT] Compiling {Path.GetFileName(xmlPath)}...");
                    var xmlDoc = new System.Xml.XmlDocument();
                    xmlDoc.Load(xmlPath);
                    YftFile yft = XmlYft.GetYft(xmlDoc);
                    byte[] data = yft.Save();
                    string outPath = xmlPath.Substring(0, xmlPath.Length - 4); // strip .xml
                    File.WriteAllBytes(outPath, data);
                    Console.WriteLine($"[OK] Wrote {outPath} ({data.Length} bytes)");
                    compiled++;
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[ERROR] YFT compile failed for {xmlPath}: {ex.Message}");
                }
            }

            Console.WriteLine($"Done. Compiled {compiled} binary file(s).");
            return 0;
        }
    }
}
