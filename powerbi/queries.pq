// Campaign
let
    Rows = #table(
        type table [campaign_code = text, campaign_name = text, budget_azn = number],
        {
            {"METER_APP", "Meter readings in the app", 750},
            {"SAVE_WINTER", "Winter energy saving tips", 450},
            {"AUTOPAY", "Automatic payment sign-up", 1100},
            {"SAFETY_HOME", "Electrical safety at home", 1000},
            {"COOL_SMART", "Summer cooling advice", 600}
        })
in
    Rows

// CheckedLoads
let
    Source = Csv.Document(File.Contents(DataFolder & "channel_export.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Metrics = {"sent", "delivered", "opened", "clicked", "leads", "spend_azn"},
    Typed = Table.TransformColumnTypes(Headers, {
        {"load_id", Int64.Type}, {"sent", Int64.Type}, {"delivered", Int64.Type},
        {"opened", Int64.Type}, {"clicked", Int64.Type}, {"leads", Int64.Type},
        {"spend_azn", Currency.Type}}, "en-US"),
    KeyCheck = if List.Contains(Typed[load_id], null)
        or List.Count(List.Distinct(Typed[load_id])) <> Table.RowCount(Typed)
        then error "Each load must have a unique non-null load_id." else Typed,
    Numeric = Table.ReplaceErrorValues(KeyCheck, List.Transform(Metrics, each {_, null})),
    ParseDate = (s as nullable text) as nullable date =>
        let
            mask = if s <> null and Text.Contains(s, ".") then "dd.MM.yyyy" else "yyyy-MM-dd",
            options = [Format = mask, Culture = "en-US"],
            d = try Date.FromText(s, options) otherwise null
        in
            if d <> null and Date.ToText(d, options) = s then d else null,
    Aliases = [#"E-MAIL" = "EMAIL", #"SOCIAL ADS" = "SOCIAL", #"APP PUSH" = "PUSH"],
    Normalize = (s as nullable text) as nullable text =>
        let ch = Text.Upper(Text.Trim(s, " "), "en-US")
        in if ch = null then null else Record.FieldOrDefault(Aliases, ch, ch),
    Canonical = Table.TransformColumns(Numeric, {
        {"report_date", ParseDate, type nullable date},
        {"channel", Normalize, type nullable text}}),
    Checked = Table.AddColumn(Canonical, "issue", each
        if [report_date] = null then "BAD_DATE"
        else if not List.Contains(Campaign[campaign_code], [campaign_code]) then "UNKNOWN_CAMPAIGN"
        else if not List.Contains({"SMS","EMAIL","PUSH","SOCIAL"}, [channel]) then "BAD_CHANNEL"
        else if List.Contains({[sent],[delivered],[opened],[clicked],[leads],[spend_azn]}, null)
            then "MISSING_VALUE"
        else if [spend_azn] < 0 then "NEGATIVE_SPEND"
        else if [sent] < [delivered] or [delivered] < [opened] or [opened] < [clicked]
             or [clicked] < [leads] or [leads] < 0 then "BAD_FUNNEL"
        else null, type nullable text),
    Keys = {"report_date", "channel", "campaign_code"},
    FirstValid = Table.Group(Table.SelectRows(Checked, each [issue] = null), Keys,
        {{"first_id", each List.Min([load_id]), Int64.Type}}),
    Joined = Table.NestedJoin(Checked, Keys, FirstValid, Keys, "winner", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Joined, "winner", {"first_id"}),
    Classified = Table.AddColumn(Expanded, "reject_reason", each
        if [issue] <> null then [issue]
        else if [load_id] <> [first_id] then "DUPLICATE"
        else null, type nullable text)
in
    Table.RemoveColumns(Classified, {"issue", "first_id"})

// ChannelDaily
let
    Accepted = Table.SelectRows(CheckedLoads, each [reject_reason] = null)
in
    Table.RemoveColumns(Accepted, {"reject_reason"})

// RejectedLoads
let
    Rejected = Table.SelectRows(CheckedLoads, each [reject_reason] <> null)
in
    Table.SelectColumns(Rejected, {"load_id", "report_date", "channel", "campaign_code", "reject_reason"})
