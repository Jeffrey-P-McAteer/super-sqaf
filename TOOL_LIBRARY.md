# Super-SQAF Tool Library
*Top 3 Security and Quality Analysis Tools by Language*

## Overview
This document provides the research-backed tool library for Super-SQAF, containing the most common and effective tools for source code scanning, secret detection, and unit testing across 9 programming languages.

---

## 🔍 Source Code Scanning Tools

### Multi-Language Tools

#### **1. SonarQube Community Edition**
- **Languages**: Java, C#, JavaScript, TypeScript, Python, PHP, Go, C/C++, Rust (limited)
- **Installation**: `docker run -d sonarqube:community`
- **CLI Usage**:
  ```bash
  sonar-scanner -Dsonar.projectKey=myproject \
    -Dsonar.sources=src \
    -Dsonar.host.url=http://localhost:9000
  ```
- **HTML Reports**: Built-in web interface + exportable reports
- **SQAF Config**:
  ```toml
  [[stages.scan.tools]]
  name = "sonarqube"
  command = "sonar-scanner"
  args = ["-Dsonar.projectKey=PROJECT", "-Dsonar.sources=src"]
  ```

#### **2. Semgrep**
- **Languages**: 30+ languages including all target languages
- **Installation**: `pip install semgrep`
- **CLI Usage**:
  ```bash
  semgrep --config=auto --json --output=results.json
  semgrep --config=p/security-audit --html --output=report.html
  ```
- **SQAF Config**:
  ```toml
  [[stages.scan.tools]]
  name = "semgrep"
  command = "semgrep"
  args = ["--config=auto", "--json", "--output=semgrep-report.json"]
  ```

#### **3. CodeQL (GitHub)**
- **Languages**: C/C++, C#, Java, JavaScript/TypeScript, Python, Ruby, Go
- **Installation**: Download CodeQL CLI from GitHub
- **CLI Usage**:
  ```bash
  codeql database create mydb --language=java
  codeql database analyze mydb --format=sarif-latest --output=results.sarif
  ```

### Language-Specific Tools

#### **🦀 Rust**
1. **Clippy** (built-in)
   ```toml
   [[stages.scan.tools]]
   name = "clippy"
   command = "cargo"
   args = ["clippy", "--", "-D", "warnings", "--message-format=json"]
   ```

2. **cargo-audit**
   ```toml
   [[stages.scan.tools]]
   name = "cargo-audit"
   command = "cargo"
   args = ["audit", "--format", "json", "--output", "audit-report.json"]
   ```

3. **Kani Rust Verifier**
   ```toml
   [[stages.scan.tools]]
   name = "kani"
   command = "cargo"
   args = ["kani", "--output-format=json"]
   ```

#### **⚡ C/C++**
1. **Clang Static Analyzer**
   ```toml
   [[stages.scan.tools]]
   name = "clang-analyzer"
   command = "scan-build"
   args = ["--html-title=Project Scan", "-o", "reports", "make"]
   ```

2. **Cppcheck**
   ```toml
   [[stages.scan.tools]]
   name = "cppcheck"
   command = "cppcheck"
   args = ["--enable=all", "--xml", "--xml-version=2", "src/"]
   output_file = "reports/cppcheck.xml"
   ```

3. **PVS-Studio**
   ```toml
   [[stages.scan.tools]]
   name = "pvs-studio"
   command = "PVS-Studio"
   args = ["--cfg", "config.cfg", "--output-file", "results.plog"]
   ```

#### **☕ Java**
1. **SpotBugs + FindSecBugs**
   ```toml
   [[stages.scan.tools]]
   name = "spotbugs"
   command = "java"
   args = ["-jar", "spotbugs.jar", "-textui", "-html", "-output", "report.html", "project.jar"]
   ```

2. **PMD**
   ```toml
   [[stages.scan.tools]]
   name = "pmd"
   command = "pmd"
   args = ["check", "-d", "src", "-f", "html", "-R", "rulesets/java/quickstart.xml", "-r", "report.html"]
   ```

3. **Checkstyle**
   ```toml
   [[stages.scan.tools]]
   name = "checkstyle"
   command = "java"
   args = ["-jar", "checkstyle.jar", "-c", "config.xml", "-f", "xml", "-o", "report.xml", "src/"]
   ```

#### **🐍 Python**
1. **Bandit**
   ```toml
   [[stages.scan.tools]]
   name = "bandit"
   command = "bandit"
   args = ["-r", "src/", "-f", "json", "-o", "report.json"]
   ```

2. **Pylint**
   ```toml
   [[stages.scan.tools]]
   name = "pylint"
   command = "pylint"
   args = ["--output-format=json", "src/"]
   output_file = "reports/pylint-report.json"
   ```

3. **Flake8**
   ```toml
   [[stages.scan.tools]]
   name = "flake8"
   command = "flake8"
   args = ["--format=json", "--output-file=report.json", "src/"]
   ```

#### **🔷 C#/.NET**
1. **Roslyn Analyzers**
   ```toml
   [[stages.scan.tools]]
   name = "roslyn"
   command = "dotnet"
   args = ["build", "--verbosity", "normal", "--logger", "trx"]
   ```

2. **Security Code Scan**
   ```toml
   [[stages.scan.tools]]
   name = "security-code-scan"
   command = "dotnet"
   args = ["build", "--configuration", "Release"]
   ```

#### **🟨 Node.js/NPM**
1. **ESLint + Security Plugins**
   ```toml
   [[stages.scan.tools]]
   name = "eslint"
   command = "npx"
   args = ["eslint", "src/", "--format", "json", "--output-file", "report.json"]
   ```

2. **npm audit**
   ```toml
   [[stages.scan.tools]]
   name = "npm-audit"
   command = "npm"
   args = ["audit", "--json"]
   output_file = "reports/npm-audit.json"
   ```

#### **📊 R**
1. **lintr**
   ```toml
   [[stages.scan.tools]]
   name = "lintr"
   command = "Rscript"
   args = ["-e", "lintr::lint_dir('src')"]
   ```

#### **🔬 Julia**
1. **StaticLint.jl**
   ```toml
   [[stages.scan.tools]]
   name = "staticlint"
   command = "julia"
   args = ["-e", "using StaticLint; lint_package(\".\")"]
   ```

#### **💙 PowerShell**
1. **PSScriptAnalyzer**
   ```toml
   [[stages.scan.tools]]
   name = "psscriptanalyzer"
   command = "pwsh"
   args = ["-Command", "Invoke-ScriptAnalyzer -Path src/ -ReportSummary -Format NUnitXml"]
   ```

---

## 🔐 Secret Detection Tools

### **1. TruffleHog** (Recommended)
- **Installation**: `go install github.com/trufflesecurity/trufflehog/v3@latest`
- **Features**: 800+ secret types, API verification
- **SQAF Config**:
  ```toml
  [[stages.secrets.tools]]
  name = "trufflehog"
  command = "trufflehog"
  args = ["filesystem", ".", "--json", "--only-verified"]
  ```

### **2. Gitleaks**
- **Installation**: `brew install gitleaks`
- **Features**: Git-focused, fast scanning
- **SQAF Config**:
  ```toml
  [[stages.secrets.tools]]
  name = "gitleaks"
  command = "gitleaks"
  args = ["detect", "--source=.", "--report-path=report.json"]
  ```

### **3. detect-secrets**
- **Installation**: `pip install detect-secrets`
- **Features**: Baseline management, enterprise-focused
- **SQAF Config**:
  ```toml
  [[stages.secrets.tools]]
  name = "detect-secrets"
  command = "detect-secrets"
  args = ["scan", "--baseline", ".secrets.baseline"]
  ```

---

## 🧪 Unit Testing Frameworks

### **🦀 Rust - cargo test**
```toml
[[stages.test.tools]]
name = "cargo-test"
command = "cargo"
args = ["test", "--no-fail-fast", "--message-format=json"]

[[stages.test.tools]]
name = "cargo-tarpaulin"
command = "cargo"
args = ["tarpaulin", "--out", "Html", "--output-dir", "coverage"]
```

### **⚡ C++ - Google Test**
```toml
[[stages.test.tools]]
name = "gtest"
command = "./test_runner"
args = ["--gtest_output=xml:report.xml"]

[[stages.test.tools]]
name = "gcovr"
command = "gcovr"
args = ["--html", "--html-details", "-o", "coverage.html"]
```

### **☕ Java - JUnit 5**
```toml
[[stages.test.tools]]
name = "maven-test"
command = "mvn"
args = ["test", "-Dtest=TestClass#testMethod"]

[[stages.test.tools]]
name = "gradle-test"
command = "gradle"
args = ["test", "--tests", "TestClass.testMethod"]
```

### **🐍 Python - pytest**
```toml
[[stages.test.tools]]
name = "pytest"
command = "pytest"
args = ["--html=report.html", "--self-contained-html", "--cov=src", "--cov-report=html"]
```

### **🔷 C#/.NET - xUnit**
```toml
[[stages.test.tools]]
name = "dotnet-test"
command = "dotnet"
args = ["test", "--logger", "html", "--results-directory", "TestResults"]

[[stages.test.tools]]
name = "reportgenerator"
command = "reportgenerator"
args = ["-reports:coverage.xml", "-targetdir:html-report"]
```

### **🟨 Node.js - Jest**
```toml
[[stages.test.tools]]
name = "jest"
command = "jest"
args = ["--coverage", "--coverageReporters=html", "--outputFile=test-results.json", "--json"]
```

### **📊 R - testthat**
```toml
[[stages.test.tools]]
name = "testthat"
command = "Rscript"
args = ["-e", "testthat::test_dir('tests')"]

[[stages.test.tools]]
name = "covr"
command = "Rscript"
args = ["-e", "covr::report(covr::package_coverage(), file = 'coverage.html')"]
```

### **🔬 Julia - Test.jl**
```toml
[[stages.test.tools]]
name = "julia-test"
command = "julia"
args = ["--project=.", "-e", "using Pkg; Pkg.test()"]
```

### **💙 PowerShell - Pester**
```toml
[[stages.test.tools]]
name = "pester"
command = "pwsh"
args = ["-Command", "Invoke-Pester -OutputFormat NUnitXml -OutputFile TestResults.xml"]
```

---

## 🚀 Usage Examples

### Basic Usage
```bash
# Initialize configuration
./super-sqaf.com init

# List available stages
./super-sqaf.com list

# Run specific stage
./super-sqaf.com scan

# Run with environment variables
./super-sqaf.com build PROJECT_NAME=myapp BUILD_TYPE=release

# Use custom config file
SQAF_CONFIG=custom.toml ./super-sqaf.com test
```

### Multi-Stage Pipeline
```bash
# Run complete pipeline
./super-sqaf.com scan && \
./super-sqaf.com secrets && \
./super-sqaf.com build && \
./super-sqaf.com test && \
./super-sqaf.com deploy
```

### Language-Specific Examples
```bash
# Rust project
./super-sqaf.com scan LANGUAGE=rust

# Java project with custom tools
./super-sqaf.com scan SPOTBUGS_RULES=security.xml PMD_RULESET=custom.xml

# Multi-language project
./super-sqaf.com multi-lang LANGUAGES=java,python,javascript
```

This tool library provides a comprehensive foundation for cross-platform security and quality analysis across the most common programming languages in modern software development.