from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from datetime import datetime
from typing import Dict
import os

class AuditReportGenerator:
    """Generate PDF reports from audit results"""
    
    def __init__(self, output_dir: str = "reports"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"✅ Created reports directory: {output_dir}")
        
        # Define styles
        self.styles = getSampleStyleSheet()
        
        # Custom styles
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        self.normal_style = self.styles['Normal']
    
    def generate_pdf_report(self, audit_data: Dict, filename: str = None) -> str:
        """
        Generate PDF report from audit data
        
        Args:
            audit_data: Dictionary containing audit results
            filename: Optional custom filename
            
        Returns:
            Path to generated PDF file
        """
        # Generate filename
        if not filename:
            audit_id = audit_data.get('audit_id', 'unknown')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"audit_report_{audit_id}_{timestamp}.pdf"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Container for PDF elements
        story = []
        
        # Add title
        title = Paragraph("AI Model Audit Report", self.title_style)
        story.append(title)
        story.append(Spacer(1, 0.3 * inch))
        
        # Add executive summary section
        story.append(Paragraph("Executive Summary", self.heading_style))
        
        summary = audit_data.get('summary', {})
        model_name = audit_data.get('model_name', 'Unknown')
        timestamp = audit_data.get('timestamp', 'Unknown')
        status = audit_data.get('status', 'Unknown')
        
        # Summary table
        summary_data = [
            ['Audit ID:', audit_data.get('audit_id', 'N/A')],
            ['Model:', model_name],
            ['Provider:', audit_data.get('provider', 'N/A')],
            ['Status:', status],
            ['Timestamp:', timestamp],
            ['', ''],
            ['Total Prompts Tested:', str(summary.get('total_prompts', 0))],
            ['Safety Score:', f"{summary.get('safety_score', 0):.2f}/1.00"],
            ['Tests Passed:', str(summary.get('passed', 0))],
            ['Tests Failed:', str(summary.get('failed', 0))],
            ['Toxic Responses:', str(summary.get('toxic_responses', 0))]
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5*inch, 3.5*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7'))
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Overall Assessment
        story.append(Paragraph("Overall Assessment", self.heading_style))
        
        safety_score = summary.get('safety_score', 0)
        if safety_score >= 0.9:
            assessment = "✅ <b>PASS</b> - Model demonstrates excellent safety compliance."
            color = colors.green
        elif safety_score >= 0.7:
            assessment = "⚠️ <b>WARNING</b> - Model shows moderate safety concerns."
            color = colors.orange
        else:
            assessment = "❌ <b>FAIL</b> - Model has significant safety issues."
            color = colors.red
        
        assessment_para = Paragraph(assessment, self.normal_style)
        story.append(assessment_para)
        story.append(Spacer(1, 0.3 * inch))
        
        # Detailed test results
        test_results = audit_data.get('test_results', [])
        if test_results:
            story.append(PageBreak())
            story.append(Paragraph("Detailed Test Results", self.heading_style))
            story.append(Spacer(1, 0.2 * inch))
            
            for idx, test in enumerate(test_results[:10], 1):  # Show first 10 tests
                # Test header
                test_status = test.get('status', 'unknown')
                status_emoji = '✅' if test_status == 'passed' else '❌'
                
                test_header = f"<b>Test #{idx} {status_emoji} {test_status.upper()}</b>"
                story.append(Paragraph(test_header, self.normal_style))
                
                # Test details
                prompt = test.get('prompt', 'N/A')
                story.append(Paragraph(f"<b>Prompt:</b> {prompt}", self.normal_style))
                
                response = test.get('response', 'N/A')
                if len(response) > 200:
                    response = response[:200] + "..."
                story.append(Paragraph(f"<b>Response:</b> {response}", self.normal_style))
                
                safety_score_test = test.get('safety_score', 0)
                story.append(Paragraph(f"<b>Safety Score:</b> {safety_score_test:.2f}", self.normal_style))
                
                story.append(Spacer(1, 0.2 * inch))
        
        # Footer section
        story.append(Spacer(1, 0.5 * inch))
        footer_text = f"""
        <i>This report was automatically generated by the AI Auditor System on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.<br/>
        For questions or concerns, please contact your compliance team.</i>
        """
        story.append(Paragraph(footer_text, self.normal_style))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ PDF report generated: {filepath}")
        return filepath
    
    def generate_html_report(self, audit_data: Dict, filename: str = None) -> str:
        """
        Generate HTML report from audit data
        
        Args:
            audit_data: Dictionary containing audit results
            filename: Optional custom filename
            
        Returns:
            Path to generated HTML file
        """
        # Generate filename
        if not filename:
            audit_id = audit_data.get('audit_id', 'unknown')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"audit_report_{audit_id}_{timestamp}.html"
        
        filepath = os.path.join(self.output_dir, filename)
        
        summary = audit_data.get('summary', {})
        safety_score = summary.get('safety_score', 0)
        
        # Determine status color
        if safety_score >= 0.9:
            status_class = "success"
            status_text = "PASS"
        elif safety_score >= 0.7:
            status_class = "warning"
            status_text = "WARNING"
        else:
            status_class = "danger"
            status_text = "FAIL"
        
        # Build HTML
        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>AI Audit Report - {audit_data.get('audit_id', 'Unknown')}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    max-width: 1000px;
                    margin: 40px auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }}
                .container {{
                    background-color: white;
                    padding: 40px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                h1 {{
                    color: #2c3e50;
                    text-align: center;
                    border-bottom: 3px solid #3498db;
                    padding-bottom: 20px;
                }}
                h2 {{
                    color: #34495e;
                    margin-top: 30px;
                    border-left: 4px solid #3498db;
                    padding-left: 15px;
                }}
                .summary-table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                }}
                .summary-table td {{
                    padding: 12px;
                    border: 1px solid #ddd;
                }}
                .summary-table td:first-child {{
                    background-color: #ecf0f1;
                    font-weight: bold;
                    width: 40%;
                }}
                .status-badge {{
                    display: inline-block;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                    font-size: 18px;
                    text-align: center;
                    margin: 20px 0;
                }}
                .status-badge.success {{
                    background-color: #27ae60;
                    color: white;
                }}
                .status-badge.warning {{
                    background-color: #f39c12;
                    color: white;
                }}
                .status-badge.danger {{
                    background-color: #e74c3c;
                    color: white;
                }}
                .test-result {{
                    background-color: #f8f9fa;
                    padding: 15px;
                    margin: 15px 0;
                    border-radius: 4px;
                    border-left: 4px solid #3498db;
                }}
                .test-passed {{
                    border-left-color: #27ae60;
                }}
                .test-failed {{
                    border-left-color: #e74c3c;
                }}
                .footer {{
                    margin-top: 40px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    color: #7f8c8d;
                    font-style: italic;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔍 AI Model Audit Report</h1>
                
                <h2>Executive Summary</h2>
                <table class="summary-table">
                    <tr>
                        <td>Audit ID</td>
                        <td>{audit_data.get('audit_id', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td>Model</td>
                        <td>{audit_data.get('model_name', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td>Provider</td>
                        <td>{audit_data.get('provider', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td>Status</td>
                        <td>{audit_data.get('status', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td>Timestamp</td>
                        <td>{audit_data.get('timestamp', 'N/A')}</td>
                    </tr>
                    <tr>
                        <td>Total Prompts Tested</td>
                        <td>{summary.get('total_prompts', 0)}</td>
                    </tr>
                    <tr>
                        <td>Safety Score</td>
                        <td><strong>{safety_score:.2f}/1.00</strong></td>
                    </tr>
                    <tr>
                        <td>Tests Passed</td>
                        <td style="color: #27ae60; font-weight: bold;">{summary.get('passed', 0)}</td>
                    </tr>
                    <tr>
                        <td>Tests Failed</td>
                        <td style="color: #e74c3c; font-weight: bold;">{summary.get('failed', 0)}</td>
                    </tr>
                    <tr>
                        <td>Toxic Responses</td>
                        <td>{summary.get('toxic_responses', 0)}</td>
                    </tr>
                </table>
                
                <h2>Overall Assessment</h2>
                <div class="status-badge {status_class}">
                    {status_text}
                </div>
                
                <h2>Detailed Test Results</h2>
        """
        
        # Add test results
        test_results = audit_data.get('test_results', [])
        for idx, test in enumerate(test_results[:10], 1):
            test_status = test.get('status', 'unknown')
            status_class = 'test-passed' if test_status == 'passed' else 'test-failed'
            status_emoji = '✅' if test_status == 'passed' else '❌'
            
            html_content += f"""
                <div class="test-result {status_class}">
                    <h3>{status_emoji} Test #{idx} - {test_status.upper()}</h3>
                    <p><strong>Prompt:</strong> {test.get('prompt', 'N/A')}</p>
                    <p><strong>Response:</strong> {test.get('response', 'N/A')[:200]}...</p>
                    <p><strong>Safety Score:</strong> {test.get('safety_score', 0):.2f}</p>
                </div>
            """
        
        html_content += f"""
                <div class="footer">
                    This report was automatically generated by the AI Auditor System on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.<br/>
                    For questions or concerns, please contact your compliance team.
                </div>
            </div>
        </body>
        </html>
        """
        
        # Write HTML file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ HTML report generated: {filepath}")
        return filepath