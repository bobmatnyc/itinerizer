#!/usr/bin/env python3
"""
Coverage Tracking and Analysis Script for Itinerizer

This script provides advanced coverage tracking capabilities including:
- Historical coverage tracking
- Coverage trend analysis
- Coverage reporting with detailed metrics
- Integration with CI/CD systems
- Coverage badge generation
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
import argparse
import sys
from typing import Dict, List, Optional
import subprocess
import sqlite3
from dataclasses import dataclass, asdict
from enum import Enum


class CoverageFormat(Enum):
    XML = "xml"
    JSON = "json"
    HTML = "html"
    LCOV = "lcov"


@dataclass
class CoverageMetrics:
    timestamp: str
    branch: str
    commit_hash: str
    total_statements: int
    covered_statements: int
    missing_statements: int
    line_coverage: float
    branch_coverage: float
    function_coverage: float
    complexity_score: float
    test_count: int
    test_duration: float


class CoverageTracker:
    def __init__(self, project_root: Path, db_path: Optional[Path] = None):
        self.project_root = project_root
        self.db_path = db_path or (project_root / ".coverage_history.db")
        self.coverage_dir = project_root / "htmlcov"
        self.reports_dir = project_root / "test-reports"
        self.init_database()

    def init_database(self):
        """Initialize the coverage history database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS coverage_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                branch TEXT NOT NULL,
                commit_hash TEXT,
                total_statements INTEGER,
                covered_statements INTEGER,
                missing_statements INTEGER,
                line_coverage REAL,
                branch_coverage REAL,
                function_coverage REAL,
                complexity_score REAL,
                test_count INTEGER,
                test_duration REAL,
                data TEXT
            )
        """)
        
        conn.commit()
        conn.close()

    def get_git_info(self) -> Dict[str, str]:
        """Get current git branch and commit hash."""
        try:
            branch = subprocess.check_output(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                cwd=self.project_root,
                text=True
            ).strip()
            
            commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                cwd=self.project_root,
                text=True
            ).strip()
            
            return {"branch": branch, "commit": commit}
        except subprocess.CalledProcessError:
            return {"branch": "unknown", "commit": "unknown"}

    def parse_coverage_xml(self, xml_path: Path) -> Optional[CoverageMetrics]:
        """Parse coverage data from XML file."""
        if not xml_path.exists():
            return None

        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            
            # Get basic metrics
            line_rate = float(root.get('line-rate', 0))
            branch_rate = float(root.get('branch-rate', 0))
            lines_covered = int(root.get('lines-covered', 0))
            lines_valid = int(root.get('lines-valid', 0))
            branches_covered = int(root.get('branches-covered', 0))
            branches_valid = int(root.get('branches-valid', 0))
            
            # Calculate complexity (simplified)
            complexity = self.calculate_complexity()
            
            git_info = self.get_git_info()
            
            return CoverageMetrics(
                timestamp=datetime.now().isoformat(),
                branch=git_info["branch"],
                commit_hash=git_info["commit"],
                total_statements=lines_valid,
                covered_statements=lines_covered,
                missing_statements=lines_valid - lines_covered,
                line_coverage=line_rate * 100,
                branch_coverage=branch_rate * 100,
                function_coverage=0.0,  # Would need more detailed parsing
                complexity_score=complexity,
                test_count=self.get_test_count(),
                test_duration=0.0  # Would need test execution time
            )
        except Exception as e:
            print(f"Error parsing coverage XML: {e}")
            return None

    def calculate_complexity(self) -> float:
        """Calculate code complexity score."""
        try:
            # Simple complexity calculation based on file count and size
            python_files = list(self.project_root.glob("**/*.py"))
            total_lines = 0
            for file_path in python_files:
                if "venv" in str(file_path) or "__pycache__" in str(file_path):
                    continue
                try:
                    with open(file_path, 'r') as f:
                        total_lines += len(f.readlines())
                except Exception:
                    continue
            
            return total_lines / len(python_files) if python_files else 0.0
        except Exception:
            return 0.0

    def get_test_count(self) -> int:
        """Get total number of tests."""
        try:
            result = subprocess.run(
                ["python", "-m", "pytest", "--collect-only", "-q"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            output_lines = result.stdout.split('\n')
            for line in output_lines:
                if "test" in line and "collected" in line:
                    # Extract number from "collected X items"
                    words = line.split()
                    for i, word in enumerate(words):
                        if word == "collected" and i + 1 < len(words):
                            try:
                                return int(words[i + 1])
                            except ValueError:
                                continue
            return 0
        except Exception:
            return 0

    def store_metrics(self, metrics: CoverageMetrics):
        """Store coverage metrics in database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO coverage_history (
                timestamp, branch, commit_hash, total_statements, covered_statements,
                missing_statements, line_coverage, branch_coverage, function_coverage,
                complexity_score, test_count, test_duration, data
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metrics.timestamp,
            metrics.branch,
            metrics.commit_hash,
            metrics.total_statements,
            metrics.covered_statements,
            metrics.missing_statements,
            metrics.line_coverage,
            metrics.branch_coverage,
            metrics.function_coverage,
            metrics.complexity_score,
            metrics.test_count,
            metrics.test_duration,
            json.dumps(asdict(metrics))
        ))
        
        conn.commit()
        conn.close()

    def get_coverage_history(self, branch: str = None, limit: int = 50) -> List[CoverageMetrics]:
        """Get coverage history from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT data FROM coverage_history"
        params = []
        
        if branch:
            query += " WHERE branch = ?"
            params.append(branch)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [CoverageMetrics(**json.loads(row[0])) for row in rows]

    def analyze_trends(self, days: int = 30) -> Dict:
        """Analyze coverage trends over time."""
        history = self.get_coverage_history(limit=days * 10)  # Approximate daily runs
        
        if len(history) < 2:
            return {"trend": "insufficient_data"}
        
        recent = history[:len(history)//2]
        older = history[len(history)//2:]
        
        recent_avg = sum(m.line_coverage for m in recent) / len(recent)
        older_avg = sum(m.line_coverage for m in older) / len(older)
        
        trend = "improving" if recent_avg > older_avg else "declining" if recent_avg < older_avg else "stable"
        
        return {
            "trend": trend,
            "recent_average": recent_avg,
            "older_average": older_avg,
            "change": recent_avg - older_avg,
            "total_runs": len(history)
        }

    def generate_badge(self, coverage: float, output_path: Path):
        """Generate a coverage badge."""
        if coverage >= 90:
            color = "brightgreen"
        elif coverage >= 80:
            color = "green"
        elif coverage >= 70:
            color = "yellow"
        elif coverage >= 60:
            color = "orange"
        else:
            color = "red"
        
        badge_url = f"https://img.shields.io/badge/coverage-{coverage:.1f}%25-{color}"
        
        try:
            import urllib.request
            urllib.request.urlretrieve(badge_url, output_path)
            print(f"Coverage badge generated: {output_path}")
        except Exception as e:
            print(f"Failed to generate badge: {e}")

    def generate_report(self, output_format: str = "html"):
        """Generate a comprehensive coverage report."""
        self.reports_dir.mkdir(exist_ok=True)
        
        # Get latest metrics
        history = self.get_coverage_history(limit=1)
        if not history:
            print("No coverage data found")
            return
        
        latest = history[0]
        trends = self.analyze_trends()
        
        if output_format == "html":
            self.generate_html_report(latest, trends)
        elif output_format == "json":
            self.generate_json_report(latest, trends)
        else:
            self.generate_text_report(latest, trends)

    def generate_html_report(self, metrics: CoverageMetrics, trends: Dict):
        """Generate HTML coverage report."""
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Itinerizer Coverage Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; }}
        .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #e9ecef; border-radius: 5px; }}
        .trend-up {{ color: green; }}
        .trend-down {{ color: red; }}
        .trend-stable {{ color: blue; }}
        .coverage-high {{ background-color: #d4edda; }}
        .coverage-medium {{ background-color: #fff3cd; }}
        .coverage-low {{ background-color: #f8d7da; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🧪 Itinerizer Coverage Report</h1>
        <p>Generated: {metrics.timestamp}</p>
        <p>Branch: <strong>{metrics.branch}</strong></p>
        <p>Commit: <code>{metrics.commit_hash[:8]}</code></p>
    </div>
    
    <h2>Coverage Metrics</h2>
    <div class="metric coverage-{'high' if metrics.line_coverage >= 80 else 'medium' if metrics.line_coverage >= 60 else 'low'}">
        <h3>Line Coverage</h3>
        <p><strong>{metrics.line_coverage:.2f}%</strong></p>
        <p>{metrics.covered_statements}/{metrics.total_statements} lines</p>
    </div>
    
    <div class="metric">
        <h3>Branch Coverage</h3>
        <p><strong>{metrics.branch_coverage:.2f}%</strong></p>
    </div>
    
    <div class="metric">
        <h3>Test Count</h3>
        <p><strong>{metrics.test_count}</strong> tests</p>
    </div>
    
    <div class="metric">
        <h3>Code Complexity</h3>
        <p><strong>{metrics.complexity_score:.1f}</strong></p>
    </div>
    
    <h2>Trends</h2>
    <div class="metric">
        <h3>Trend Analysis</h3>
        <p class="trend-{trends.get('trend', 'stable').replace('ing', '').replace('stable', 'stable')}">
            <strong>{trends.get('trend', 'unknown').title()}</strong>
        </p>
        <p>Change: {trends.get('change', 0):.2f}%</p>
        <p>Recent Average: {trends.get('recent_average', 0):.2f}%</p>
    </div>
    
    <h2>Files with Low Coverage</h2>
    <p><em>Detailed file coverage analysis would require additional parsing...</em></p>
    
    <hr>
    <p><small>Report generated by Itinerizer Coverage Tracker</small></p>
</body>
</html>
        """
        
        output_path = self.reports_dir / "coverage-report.html"
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        print(f"HTML report generated: {output_path}")

    def generate_json_report(self, metrics: CoverageMetrics, trends: Dict):
        """Generate JSON coverage report."""
        report = {
            "metrics": asdict(metrics),
            "trends": trends,
            "generated_at": datetime.now().isoformat()
        }
        
        output_path = self.reports_dir / "coverage-report.json"
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"JSON report generated: {output_path}")

    def generate_text_report(self, metrics: CoverageMetrics, trends: Dict):
        """Generate text coverage report."""
        report = f"""
Itinerizer Coverage Report
========================

Generated: {metrics.timestamp}
Branch: {metrics.branch}
Commit: {metrics.commit_hash[:8]}

Coverage Metrics:
- Line Coverage: {metrics.line_coverage:.2f}% ({metrics.covered_statements}/{metrics.total_statements})
- Branch Coverage: {metrics.branch_coverage:.2f}%
- Missing Lines: {metrics.missing_statements}
- Test Count: {metrics.test_count}
- Code Complexity: {metrics.complexity_score:.1f}

Trends:
- Overall Trend: {trends.get('trend', 'unknown').title()}
- Recent Average: {trends.get('recent_average', 0):.2f}%
- Change: {trends.get('change', 0):+.2f}%
        """
        
        output_path = self.reports_dir / "coverage-report.txt"
        with open(output_path, 'w') as f:
            f.write(report)
        
        print(f"Text report generated: {output_path}")

    def check_threshold(self, threshold: float) -> bool:
        """Check if coverage meets threshold."""
        history = self.get_coverage_history(limit=1)
        if not history:
            return False
        
        return history[0].line_coverage >= threshold


def main():
    parser = argparse.ArgumentParser(description="Itinerizer Coverage Tracker")
    parser.add_argument("--project-root", type=Path, default=Path.cwd(),
                       help="Project root directory")
    parser.add_argument("--coverage-file", type=Path, default=Path("coverage.xml"),
                       help="Coverage XML file path")
    parser.add_argument("--track", action="store_true",
                       help="Track coverage metrics")
    parser.add_argument("--report", choices=["html", "json", "text"], default="html",
                       help="Generate coverage report")
    parser.add_argument("--badge", type=Path,
                       help="Generate coverage badge at specified path")
    parser.add_argument("--threshold", type=float,
                       help="Check coverage threshold")
    parser.add_argument("--trends", action="store_true",
                       help="Show coverage trends")
    parser.add_argument("--history", type=int, default=10,
                       help="Show coverage history (number of runs)")

    args = parser.parse_args()

    tracker = CoverageTracker(args.project_root)

    if args.track:
        print("📊 Tracking coverage metrics...")
        metrics = tracker.parse_coverage_xml(args.coverage_file)
        if metrics:
            tracker.store_metrics(metrics)
            print(f"✅ Coverage tracked: {metrics.line_coverage:.2f}%")
        else:
            print("❌ Failed to parse coverage data")
            sys.exit(1)

    if args.report:
        print(f"📋 Generating {args.report} report...")
        tracker.generate_report(args.report)

    if args.badge:
        print("🏷️ Generating coverage badge...")
        history = tracker.get_coverage_history(limit=1)
        if history:
            tracker.generate_badge(history[0].line_coverage, args.badge)
        else:
            print("❌ No coverage data found for badge generation")

    if args.threshold is not None:
        print(f"🎯 Checking coverage threshold ({args.threshold}%)...")
        if tracker.check_threshold(args.threshold):
            print("✅ Coverage threshold met")
        else:
            print("❌ Coverage below threshold")
            sys.exit(1)

    if args.trends:
        print("📈 Analyzing coverage trends...")
        trends = tracker.analyze_trends()
        print(f"Trend: {trends['trend']}")
        print(f"Recent Average: {trends.get('recent_average', 0):.2f}%")
        print(f"Change: {trends.get('change', 0):+.2f}%")

    if args.history:
        print(f"📚 Showing last {args.history} coverage runs...")
        history = tracker.get_coverage_history(limit=args.history)
        for i, metrics in enumerate(history, 1):
            print(f"{i:2d}. {metrics.timestamp[:10]} | {metrics.line_coverage:6.2f}% | {metrics.branch} | {metrics.commit_hash[:8]}")


if __name__ == "__main__":
    main()