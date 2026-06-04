using System.Diagnostics;
using DiagnosticPlatform.Core.Engine;
using DiagnosticPlatform.Core.Models;
using DiagnosticPlatform.Collectors;

namespace DiagnosticPlatform.Collectors.EventLog;

public class EventLogCollector : CollectorBase
{
    public override string Name => "EventLog";
    private readonly SignalNormalizer _normalizer = new();

    protected override async Task<List<Signal>> CollectSignalsAsync()
    {
        return await Task.Run(() =>
        {
            var signals = new List<Signal>();
            var cutoff = DateTime.Now.AddDays(-7);
            var logNames = new[] { "System", "Application" };

            var total = 0;
            var error = 0;
            var warning = 0;
            var critical = 0;
            var topSourceCounts = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);

            foreach (var logName in logNames)
            {
                var logTotal = 0;
                var logError = 0;
                var logWarning = 0;
                var logCritical = 0;

                try
                {
                    using var log = new System.Diagnostics.EventLog(logName);
                    foreach (EventLogEntry entry in log.Entries)
                    {
                        if (entry.TimeGenerated < cutoff)
                            continue;

                        logTotal++;
                        total++;

                        if (!string.IsNullOrWhiteSpace(entry.Source))
                        {
                            topSourceCounts.TryGetValue(entry.Source, out var count);
                            topSourceCounts[entry.Source] = count + 1;
                        }

                        switch (entry.EntryType)
                        {
                            case EventLogEntryType.Error:
                                logError++;
                                error++;
                                break;
                            case EventLogEntryType.Warning:
                                logWarning++;
                                warning++;
                                break;
                            case EventLogEntryType.FailureAudit:
                                logCritical++;
                                critical++;
                                break;
                        }
                    }

                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_entries_7d", logTotal, "count", "EventLog"));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_errors_7d", logError, "count", "EventLog"));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_warnings_7d", logWarning, "count", "EventLog"));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_critical_7d", logCritical, "count", "EventLog"));
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"EventLog collector error ({logName}): {ex.Message}");
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_entries_7d", 0, "count", "EventLog", 0.3));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_errors_7d", 0, "count", "EventLog", 0.3));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_warnings_7d", 0, "count", "EventLog", 0.3));
                    signals.Add(_normalizer.CreateSignal($"eventlog_{logName.ToLower()}_critical_7d", 0, "count", "EventLog", 0.3));
                }
            }

            var topSource = topSourceCounts.OrderByDescending(kvp => kvp.Value).FirstOrDefault();
            if (!string.IsNullOrWhiteSpace(topSource.Key))
            {
                signals.Add(_normalizer.CreateSignal("eventlog_top_source", topSource.Key, "string", "EventLog"));
                signals.Add(_normalizer.CreateSignal("eventlog_top_source_count", topSource.Value, "count", "EventLog"));
            }
            else
            {
                signals.Add(_normalizer.CreateSignal("eventlog_top_source", "None", "string", "EventLog", 0.5));
                signals.Add(_normalizer.CreateSignal("eventlog_top_source_count", 0, "count", "EventLog", 0.5));
            }

            signals.Add(_normalizer.CreateSignal("eventlog_entries_7d", total, "count", "EventLog"));
            signals.Add(_normalizer.CreateSignal("eventlog_errors_7d", error, "count", "EventLog"));
            signals.Add(_normalizer.CreateSignal("eventlog_warnings_7d", warning, "count", "EventLog"));
            signals.Add(_normalizer.CreateSignal("eventlog_critical_7d", critical, "count", "EventLog"));
            signals.Add(_normalizer.CreateBooleanSignal("eventlog_has_recent_errors", (error + critical) > 0, "EventLog"));

            return signals;
        });
    }
}
