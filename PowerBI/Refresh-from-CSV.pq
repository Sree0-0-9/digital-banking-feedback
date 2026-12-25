let
    Raw = File.Contents(SourcePath),
    Rows = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Rows, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"topic", type text}, {"period", type text}, {"reviews", type number}, {"negative", type number}, {"positive", type number}, {"neutral", type number}, {"needs_check", type number}, {"requests", type number}, {"priority_review", type number}}, "en-NZ")
in
    Typed