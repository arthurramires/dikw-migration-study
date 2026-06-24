// Deterministic AST extractor for VB.NET via Roslyn. Emits the shared JSON schema:
//   {"nodes":[{"id","type","qualified_name"}], "relations":[{"src","dst","type"}]}
// Usage: dotnet run -c Release -- <module-dir> <out.json>
using System.Text.Json;
using Microsoft.CodeAnalysis.VisualBasic;
using Microsoft.CodeAnalysis.VisualBasic.Syntax;

var moduleDir = args.Length > 0 ? args[0] : ".";
var outPath = args.Length > 1 ? args[1] : "ast_roslyn.json";

var nodes = new List<object>();
var relations = new List<object>();

foreach (var file in Directory.EnumerateFiles(moduleDir, "*.vb", SearchOption.AllDirectories))
{
    var tree = VisualBasicSyntaxTree.ParseText(File.ReadAllText(file));
    var root = tree.GetRoot();

    foreach (var t in root.DescendantNodes().OfType<TypeBlockSyntax>())
    {
        var name = t.BlockStatement.Identifier.Text;
        nodes.Add(new { id = name, type = "Type", qualified_name = name });
    }

    foreach (var m in root.DescendantNodes().OfType<MethodBlockSyntax>())
    {
        var mname = m.SubOrFunctionStatement.Identifier.Text;
        var enclosing = m.Ancestors().OfType<TypeBlockSyntax>()
                         .FirstOrDefault()?.BlockStatement.Identifier.Text ?? "";
        var qn = string.IsNullOrEmpty(enclosing) ? mname : $"{enclosing}.{mname}";
        nodes.Add(new { id = qn, type = "Method", qualified_name = qn });

        foreach (var inv in m.DescendantNodes().OfType<InvocationExpressionSyntax>())
            relations.Add(new { src = qn, dst = inv.Expression.ToString(), type = "calls" });
    }
}

var json = JsonSerializer.Serialize(new { nodes, relations },
                                    new JsonSerializerOptions { WriteIndented = true });
Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(outPath))!);
File.WriteAllText(outPath, json);
Console.WriteLine($"wrote {outPath}: {nodes.Count} nodes, {relations.Count} relations");
