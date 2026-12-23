using System.Text.Json;
using ACadSharp.IO;
using ACadSharp.Tables;

if (args.Length != 3 || args[0] != "convert")
{
    Console.Error.WriteLine("Usage: PaftaDwgReader convert <input.dwg> <output.dxf>");
    return 64;
}

var notices = new List<ReaderNotice>();
void Notify(object? sender, NotificationEventArgs e)
{
    var type = e.NotificationType.ToString();
    var message = e.Message;
    // An unreadable dimension style is annotation styling, not geometry: the
    // drawing's entities and block inventories are still checked downstream.
    // It is reported (never silently dropped) as a non-blocking degradation.
    if (type.Equals("Error", StringComparison.OrdinalIgnoreCase)
        && message.StartsWith("Could not read DIMSTYLE with handle", StringComparison.Ordinal))
        type = "DegradedStyle";
    // A LAYOUT object is a sheet's page setup (plot settings, paper size),
    // not geometry: model space and every block are still read and their
    // inventories still checked downstream. Seen on a real Sta4CAD export
    // written by another DWG library (public dataset, docs §90): the whole
    // drawing was rejected for its two unreadable LAYOUT records. Reported,
    // never hidden, as a non-blocking degradation.
    if (type.Equals("Error", StringComparison.OrdinalIgnoreCase)
        && message.StartsWith("Could not read LAYOUT with handle", StringComparison.Ordinal))
        type = "DegradedLayout";
    notices.Add(new ReaderNotice(type, message));
}

// ACadSharp's DXF writer does not write ACAD_TABLE, and the whole conversion
// stopped on any sheet with a table (two real sheets, public dataset, docs
// §90). A table is a schedule (annotation), not drawing geometry, and the
// analysis does not read ACAD_TABLE from a DXF input either: the table is
// left out of the DXF handed to the analysis and reported, never hidden, as
// a non-blocking TableNotAnalysed notice with its handle and display block.
// (Writing it as an INSERT of its display block made the DWG path analyse
// table cells that the DXF path ignores, and its extra INSERT could mask a
// dropped INSERT in the type-count check; code review, §90.)
// The source inventories above are taken before this step: a missing
// ACAD_TABLE shows as a non-critical type difference in the Python report.
int TablolariAnalizdenCikar(ACadSharp.CadDocument document)
{
    var adet = 0;
    foreach (var record in document.BlockRecords.ToList())
    {
        foreach (var table in record.Entities.OfType<ACadSharp.Entities.TableEntity>().ToList())
        {
            var handle = table.Handle;
            var block = table.Block;
            var count = block?.Entities.Count ?? 0;
            record.SortEntitiesTable?.Remove(table);
            record.Entities.Remove(table);
            notices.Add(new ReaderNotice("TableNotAnalysed",
                $"ACAD_TABLE {handle:X} in {record.Name} (display block {block?.Name ?? "none"}, {count} entities) "
                + "is a table, not drawing geometry; it is left out of the DXF given to the analysis"));
            adet++;
        }
    }
    return adet;
}

try
{
    var input = Path.GetFullPath(args[1]);
    var output = Path.GetFullPath(args[2]);
    if (!File.Exists(input))
        throw new FileNotFoundException("DWG input does not exist", input);
    if (StringComparer.Ordinal.Equals(input, output))
        throw new InvalidOperationException("Input and output paths must differ");

    var document = DwgReader.Read(input, Notify);
    // The source inventory is fixed here, before anything is left out of the
    // output: the entity count must reconcile with the type counts below, and
    // both describe the DWG as read, not the DXF that is written.
    var entityCount = document.Entities.Count;
    var modelspaceTypeCounts = document.Entities
        .GroupBy(entity => entity.ObjectName, StringComparer.OrdinalIgnoreCase)
        .OrderBy(group => group.Key, StringComparer.OrdinalIgnoreCase)
        .ToDictionary(group => group.Key, group => group.Count(), StringComparer.OrdinalIgnoreCase);
    var blockEntityTypeCounts = document.BlockRecords
        .Where(block => !block.Name.Equals(BlockRecord.ModelSpaceName, StringComparison.OrdinalIgnoreCase)
            && !block.Name.Equals(BlockRecord.PaperSpaceName, StringComparison.OrdinalIgnoreCase))
        .SelectMany(block => block.Entities)
        .GroupBy(entity => entity.ObjectName, StringComparer.OrdinalIgnoreCase)
        .OrderBy(group => group.Key, StringComparer.OrdinalIgnoreCase)
        .ToDictionary(group => group.Key, group => group.Count(), StringComparer.OrdinalIgnoreCase);
    var blockDefinitionCount = document.BlockRecords.Count(block =>
        !block.Name.Equals(BlockRecord.ModelSpaceName, StringComparison.OrdinalIgnoreCase)
        && !block.Name.Equals(BlockRecord.PaperSpaceName, StringComparison.OrdinalIgnoreCase));
    if (notices.Any(IsBlockingNotice))
    {
        WriteResult(new("reader_error", document.Header.Version.ToString(),
            Convert.ToInt32(document.Header.InsUnits),
            Convert.ToInt32(document.Header.MeasurementUnits), entityCount,
            document.Layers.Count, document.BlockRecords.Count, notices,
            ModelspaceTypeCounts: modelspaceTypeCounts,
            BlockDefinitionCount: blockDefinitionCount,
            BlockEntityTypeCounts: blockEntityTypeCounts));
        return 2;
    }

    Directory.CreateDirectory(Path.GetDirectoryName(output)!);
    TablolariAnalizdenCikar(document);
    DxfWriter.Write(output, document, false, null, Notify);
    if (notices.Any(IsBlockingNotice))
    {
        try { File.Delete(output); }
        catch (IOException) { }
        WriteResult(new("writer_error", document.Header.Version.ToString(),
            Convert.ToInt32(document.Header.InsUnits),
            Convert.ToInt32(document.Header.MeasurementUnits), entityCount,
            document.Layers.Count, document.BlockRecords.Count, notices,
            "DXF writer produced a blocking notice; partial output was discarded",
            modelspaceTypeCounts,
            BlockDefinitionCount: blockDefinitionCount,
            BlockEntityTypeCounts: blockEntityTypeCounts));
        return 3;
    }
    if (!File.Exists(output) || new FileInfo(output).Length == 0)
        throw new IOException("ACadSharp produced no DXF output");

    WriteResult(new("converted", document.Header.Version.ToString(),
        Convert.ToInt32(document.Header.InsUnits),
        Convert.ToInt32(document.Header.MeasurementUnits), entityCount,
        document.Layers.Count, document.BlockRecords.Count, notices,
        ModelspaceTypeCounts: modelspaceTypeCounts,
        BlockDefinitionCount: blockDefinitionCount,
        BlockEntityTypeCounts: blockEntityTypeCounts));
    return 0;
}
catch (Exception ex)
{
    WriteResult(new("failed", null, null, null, null, null, null, notices,
        $"{ex.GetType().Name}: {ex.Message}"));
    return 1;
}

static bool IsBlockingNotice(ReaderNotice notice)
{
    if (notice.Type.Equals("DegradedStyle", StringComparison.Ordinal)
        || notice.Type.Equals("DegradedLayout", StringComparison.Ordinal)
        || notice.Type.Equals("TableNotAnalysed", StringComparison.Ordinal))
        return false;
    if (notice.Type.Equals("Error", StringComparison.OrdinalIgnoreCase))
        return true;
    if (notice.Type.Equals("NotImplemented", StringComparison.OrdinalIgnoreCase))
    {
        // These are non-geometric annotation/style metadata. Other
        // unimplemented records require explicit review.
        return !(notice.Message.Contains("DimensionAssociation", StringComparison.OrdinalIgnoreCase)
            || notice.Message.Contains("VisualStyle", StringComparison.OrdinalIgnoreCase));
    }
    return notice.Message.Contains("UnknownEntity", StringComparison.OrdinalIgnoreCase)
        || notice.Message.Contains("Entity not implemented", StringComparison.OrdinalIgnoreCase)
        || notice.Message.Contains("Could not read", StringComparison.OrdinalIgnoreCase)
        || notice.Message.Contains("Failed to parse", StringComparison.OrdinalIgnoreCase);
}

static void WriteResult(ReaderResult result) =>
    Console.WriteLine(JsonSerializer.Serialize(result, new JsonSerializerOptions(JsonSerializerDefaults.Web)));

sealed record ReaderNotice(string Type, string Message);
sealed record ReaderResult(
    string Status,
    string? DwgVersion,
    int? Insunits,
    int? Measurement,
    int? EntityCount,
    int? LayerCount,
    int? BlockCount,
    IReadOnlyList<ReaderNotice> Notices,
    string? Error = null,
    IReadOnlyDictionary<string, int>? ModelspaceTypeCounts = null,
    int? BlockDefinitionCount = null,
    IReadOnlyDictionary<string, int>? BlockEntityTypeCounts = null,
    int ProtocolVersion = 1);
