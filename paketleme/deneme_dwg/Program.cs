// Synthetic conversion fixture. Never uses a customer drawing.
using ACadSharp;
using ACadSharp.Entities;
using ACadSharp.IO;
using CSMath;

if (args.Length != 1) return 2;
var doc = new CadDocument();
for (var i = 0; i < 12; i++)
    doc.Entities.Add(new Line(new XYZ(i * 100, 0, 0), new XYZ(i * 100, 200, 0)));
DwgWriter.Write(args[0], doc);
return 0;
