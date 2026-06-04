"""
Report Generation Module
Generate comprehensive diagnostic reports in multiple formats (PDF, Excel, JSON)
"""

from typing import Dict, Optional, List, Any
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import json
import csv


@dataclass
class ReportConfig:
    """Configuration for report generation"""
    format_type: str  # pdf, excel, json, html
    include_health_score: bool = True
    include_recommendations: bool = True
    include_detailed_findings: bool = True
    include_historical_data: bool = False
    branding: bool = True
    signature_enabled: bool = False


class ReportGenerator:
    """Generate diagnostic reports in multiple formats"""

    def __init__(self, output_dir: Optional[str] = None):
        if output_dir is None:
            output_dir = str(Path.home() / "DiagnosticPlatform" / "reports")
        
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(
        self,
        session_id: str,
        license_key: str,
        client_id: str,
        diagnostic_results: Dict[str, Any],
        health_score: Optional[float] = None,
        recommendations: Optional[List[str]] = None,
        config: Optional[ReportConfig] = None
    ) -> Dict[str, str]:
        """
        Generate report in requested format(s)
        
        Returns:
            Dict with keys like {"pdf": "/path/to/report.pdf", "json": "/path/to/report.json"}
        """
        
        config = config or ReportConfig(format_type="json")
        files_created = {}
        
        # Prepare common report data
        report_data = self._prepare_report_data(
            session_id, license_key, client_id,
            diagnostic_results, health_score, recommendations
        )
        
        # Generate in requested format
        if config.format_type in ("json", "all"):
            json_path = self._generate_json_report(session_id, report_data)
            files_created["json"] = json_path
        
        if config.format_type in ("excel", "all"):
            excel_path = self._generate_excel_report(session_id, report_data)
            files_created["excel"] = excel_path
        
        if config.format_type in ("html", "all"):
            html_path = self._generate_html_report(session_id, report_data)
            files_created["html"] = html_path
        
        # Note: PDF generation requires external library (free tools: wkhtmltopdf, weasyprint)
        # Placeholder for PDF generation
        if config.format_type in ("pdf", "all"):
            # Would implement with wkhtmltopdf or weasyprint
            pdf_path = self._generate_pdf_report(session_id, report_data)
            if pdf_path:
                files_created["pdf"] = pdf_path
        
        return files_created

    def _prepare_report_data(
        self,
        session_id: str,
        license_key: str,
        client_id: str,
        diagnostic_results: Dict[str, Any],
        health_score: Optional[float],
        recommendations: Optional[List[str]]
    ) -> Dict[str, Any]:
        """Prepare data structure for report"""
        
        return {
            "metadata": {
                "report_id": f"report_{session_id}",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "session_id": session_id,
                "license_key": license_key,
                "client_id": client_id,
                "application_version": "1.0.0"
            },
            "summary": {
                "health_score": health_score or 0,
                "overall_status": self._score_to_status(health_score or 0),
                "diagnostics_run": len(diagnostic_results),
                "issues_found": self._count_issues(diagnostic_results),
                "recommendations": recommendations or []
            },
            "findings": self._extract_findings(diagnostic_results),
            "detailed_results": diagnostic_results,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def _generate_json_report(self, session_id: str, report_data: Dict) -> str:
        """Generate JSON report"""
        
        output_file = self.output_dir / f"report_{session_id}.json"
        
        with open(output_file, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        return str(output_file)

    def _generate_excel_report(self, session_id: str, report_data: Dict) -> str:
        """Generate Excel report with multiple sheets"""
        
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            # If openpyxl not available, generate CSV instead
            return self._generate_csv_report(session_id, report_data)
        
        output_file = self.output_dir / f"report_{session_id}.xlsx"
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Summary"
        
        # Add header
        ws['A1'] = "Diagnostic Report"
        ws['A1'].font = Font(bold=True, size=14)
        
        # Add metadata
        row = 3
        ws[f'A{row}'] = "Report Generated:"
        ws[f'B{row}'] = report_data["metadata"]["generated_at"]
        row += 1
        
        ws[f'A{row}'] = "Client ID:"
        ws[f'B{row}'] = report_data["metadata"]["client_id"]
        row += 1
        
        ws[f'A{row}'] = "Health Score:"
        ws[f'B{row}'] = report_data["summary"]["health_score"]
        row += 1
        
        ws[f'A{row}'] = "Overall Status:"
        ws[f'B{row}'] = report_data["summary"]["overall_status"]
        row += 1
        
        # Add findings sheet
        findings_sheet = wb.create_sheet("Findings")
        findings = report_data.get("findings", [])
        
        if findings:
            headers = ["Category", "Issue", "Severity", "Recommendation"]
            for col, header in enumerate(headers, 1):
                cell = findings_sheet.cell(row=1, column=col, value=header)
                cell.font = Font(bold=True)
            
            for idx, finding in enumerate(findings, 2):
                findings_sheet.cell(row=idx, column=1, value=finding.get("category"))
                findings_sheet.cell(row=idx, column=2, value=finding.get("issue"))
                findings_sheet.cell(row=idx, column=3, value=finding.get("severity"))
                findings_sheet.cell(row=idx, column=4, value=finding.get("recommendation"))
        
        # Auto-adjust column widths
        for sheet in wb.sheetnames:
            ws_auto = wb[sheet]
            for column in ws_auto.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws_auto.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(output_file)
        return str(output_file)

    def _generate_csv_report(self, session_id: str, report_data: Dict) -> str:
        """Generate CSV report (fallback if Excel not available)"""
        
        output_file = self.output_dir / f"report_{session_id}.csv"
        
        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow(["Diagnostic Report"])
            writer.writerow([])
            
            # Write metadata
            writer.writerow(["Report Metadata"])
            writer.writerow(["Key", "Value"])
            for key, value in report_data["metadata"].items():
                writer.writerow([key, value])
            
            writer.writerow([])
            writer.writerow(["Summary"])
            for key, value in report_data["summary"].items():
                if key != "recommendations":
                    writer.writerow([key, value])
            
            # Write findings
            writer.writerow([])
            writer.writerow(["Findings"])
            writer.writerow(["Category", "Issue", "Severity", "Recommendation"])
            for finding in report_data.get("findings", []):
                writer.writerow([
                    finding.get("category"),
                    finding.get("issue"),
                    finding.get("severity"),
                    finding.get("recommendation")
                ])
        
        return str(output_file)

    def _generate_html_report(self, session_id: str, report_data: Dict) -> str:
        """Generate HTML report"""
        
        output_file = self.output_dir / f"report_{session_id}.html"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Diagnostic Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
                .summary {{ background-color: #ecf0f1; padding: 15px; margin: 20px 0; border-radius: 5px; }}
                .findings {{ margin: 20px 0; }}
                .finding {{ border-left: 4px solid #3498db; padding: 10px; margin: 10px 0; }}
                .critical {{ border-left-color: #e74c3c; }}
                .warning {{ border-left-color: #f39c12; }}
                .info {{ border-left-color: #3498db; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #34495e; color: white; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Diagnostic Report</h1>
                <p>Generated: {report_data['metadata']['generated_at']}</p>
            </div>
            
            <div class="summary">
                <h2>Summary</h2>
                <p><strong>Client ID:</strong> {report_data['metadata']['client_id']}</p>
                <p><strong>Health Score:</strong> {report_data['summary']['health_score']:.0f}%</p>
                <p><strong>Status:</strong> {report_data['summary']['overall_status']}</p>
                <p><strong>Issues Found:</strong> {report_data['summary']['issues_found']}</p>
            </div>
            
            <div class="findings">
                <h2>Findings</h2>
        """
        
        # Add findings
        for finding in report_data.get("findings", []):
            severity_class = finding.get("severity", "info").lower()
            html_content += f"""
                <div class="finding {severity_class}">
                    <strong>{finding.get('category')}</strong><br>
                    {finding.get('issue')}<br>
                    <em>Recommendation: {finding.get('recommendation')}</em>
                </div>
            """
        
        html_content += """
            </div>
        </body>
        </html>
        """
        
        output_file.write_text(html_content)
        return str(output_file)

    def _generate_pdf_report(self, session_id: str, report_data: Dict) -> Optional[str]:
        """Generate PDF report (requires external tool or library)"""
        
        # Placeholder - would use wkhtmltopdf or similar
        # For now, just return None to indicate PDF not generated
        return None

    def _extract_findings(self, diagnostic_results: Dict) -> List[Dict]:
        """Extract structured findings from diagnostic results"""
        
        findings = []
        
        # Example: Extract from different result categories
        for category, results in diagnostic_results.items():
            if isinstance(results, dict):
                for key, value in results.items():
                    if isinstance(value, dict):
                        if value.get("status") == "fail" or value.get("severity") in ("critical", "high"):
                            findings.append({
                                "category": category,
                                "issue": str(key),
                                "severity": value.get("severity", "medium"),
                                "recommendation": value.get("recommended_action", "Investigate further")
                            })
        
        return findings

    def _count_issues(self, diagnostic_results: Dict) -> int:
        """Count total issues found"""
        
        count = 0
        for category, results in diagnostic_results.items():
            if isinstance(results, dict):
                for key, value in results.items():
                    if isinstance(value, dict) and value.get("status") == "fail":
                        count += 1
        
        return count

    def _score_to_status(self, score: float) -> str:
        """Convert score to status text"""
        
        if score >= 90:
            return "Excellent"
        elif score >= 75:
            return "Good"
        elif score >= 60:
            return "Fair"
        else:
            return "Poor"

    def generate_batch_report(
        self,
        batch_operation_id: str,
        batch_results: Dict,
        config: Optional[ReportConfig] = None
    ) -> Dict[str, str]:
        """Generate report for batch operations across multiple systems"""
        
        config = config or ReportConfig(format_type="json")
        files_created = {}
        
        batch_report_data = {
            "batch_operation_id": batch_operation_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": batch_results,
            "systems": batch_results.get("results", [])
        }
        
        if config.format_type in ("json", "all"):
            json_path = self._generate_json_report(batch_operation_id, batch_report_data)
            files_created["json"] = json_path
        
        if config.format_type in ("excel", "all"):
            excel_path = self._generate_excel_report(batch_operation_id, batch_report_data)
            files_created["excel"] = excel_path
        
        return files_created
