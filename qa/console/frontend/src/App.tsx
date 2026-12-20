
import type { ReactNode } from 'react'

import { useCallback, useEffect, useState } from 'react'
import {
  Activity,
  AlertCircle,
  ArrowUpRight,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  Clock3,
  Code2,
  FileBarChart,
  FlaskConical,
  Gauge,
  LayoutDashboard,
  Play,
  RefreshCw,
  Search,
  Settings,
  ShieldCheck,
  Terminal,
  Timer,
  XCircle,
} from 'lucide-react'
import {
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts'
import './App.css'

interface Overview {
  project: string
  status: string
  statistics: {
    total: number
    passed: number
    failed: number
    errors: number
    skipped: number
  }
  coverage: number | null
  duration_seconds: number | null
  last_execution: string | null
  exit_code?: number
  message?: string
}

interface RunResponse {
  status: string
  message: string
  statistics?: {
    total: number
    passed: number
    failed: number
    errors: number
    skipped: number
  }
  coverage?: number | null
  duration_seconds?: number | null
  last_execution?: string | null
  exit_code?: number
  output?: string
}

interface TestCase {
  name: string
  classname: string
  duration_seconds: number
  status: 'passed' | 'failed' | 'error' | 'skipped'
  message: string
  details: string
}

interface TestResultsResponse {
  status: string
  message?: string
  statistics?: {
    total: number
    passed: number
    failed: number
    errors: number
    skipped: number
  }
  total: number
  results: TestCase[]
}



interface CoverageFile {
  path: string
  statements: number
  covered: number
  missing: number
  percent_covered: number
  missing_lines: number[]
}

interface CoverageResponse {
  status: string
  message?: string
  summary: {
    statements: number
    covered: number
    missing: number
    percent_covered: number
  }
  total_files: number
  files: CoverageFile[]
}


interface ExecutionHistoryItem {
  id: string
  project: string
  status: string
  started_at: string | null
  finished_at: string | null
  duration_seconds: number | null
  exit_code: number | null
  test_summary: {
    total: number
    passed: number
    failed: number
    errors: number
    skipped: number
  }
  coverage: number | null
}

interface ExecutionHistoryResponse {
  status: string
  total: number
  history: ExecutionHistoryItem[]
  message?: string
}

interface ReportItem {
  title: string
  filename: string
  size_bytes: number
  last_modified: number | null
  available: boolean
}

interface ReportsResponse {
  status: string
  total: number
  reports: ReportItem[]
  message?: string
}

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Test Runner', icon: Play },
  { label: 'Test Results', icon: FlaskConical },
  { label: 'Coverage', icon: Gauge },
  { label: 'Execution History', icon: Clock3 },
  { label: 'Reports', icon: FileBarChart },
]

function App() {
  const [overview, setOverview] = useState<Overview | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activePage, setActivePage] = useState('Overview')
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [isRunning, setIsRunning] = useState(false)
  const [runResult, setRunResult] = useState<RunResponse | null>(null)
  const [runError, setRunError] = useState('')
  const [testResults, setTestResults] = useState<TestResultsResponse | null>(null)
  const [resultsLoading, setResultsLoading] = useState(false)
  const [resultsError, setResultsError] = useState('')
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [expandedTest, setExpandedTest] = useState<number | null>(null)
  const [coverageReport, setCoverageReport] =
  useState<CoverageResponse | null>(null)
  const [coverageLoading, setCoverageLoading] = useState(false)
  const [coverageError, setCoverageError] = useState('')
  const [executionHistory, setExecutionHistory] = useState<ExecutionHistoryResponse | null>(null)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historyError, setHistoryError] = useState('')
  const [reports, setReports] = useState<ReportsResponse | null>(null)
  const [reportsLoading, setReportsLoading] = useState(false)
  const [reportsError, setReportsError] = useState('')

  const loadOverview = useCallback(async () => {
    try {
      const response = await fetch('/api/qa/overview/', {
        credentials: 'include',
      })

      if (response.redirected || response.status === 302) {
        setError('Please sign in using your Django staff account.')
        setOverview(null)
        return
      }

      const contentType = response.headers.get('content-type') || ''

      if (!contentType.includes('application/json')) {
        setError('The QA API did not return JSON. Please check your Django login.')
        setOverview(null)
        return
      }

      if (!response.ok) {
        throw new Error(`QA API returned HTTP ${response.status}`)
      }

      const data: Overview = await response.json()
      setOverview(data)
      setError('')
      setLastUpdated(new Date())
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'Unable to connect to the QA backend.',
      )
    } finally {
      setLoading(false)
    }
  }, [])


  const loadTestResults = useCallback(async () => {
    setResultsLoading(true)
    setResultsError('')

    try {
      const response = await fetch('/api/qa/results/', {
        credentials: 'include',
      })

      if (response.redirected || response.status === 302) {
        throw new Error('Please sign in through Django Admin.')
      }

      const contentType = response.headers.get('content-type') || ''

      if (!contentType.includes('application/json')) {
        throw new Error('The QA API did not return JSON. Check your login.')
      }

      const data: TestResultsResponse = await response.json()

      if (!response.ok) {
        throw new Error(data.message || `HTTP ${response.status}`)
      }

      setTestResults(data)
    } catch (err) {
      setResultsError(
        err instanceof Error
          ? err.message
          : 'Unable to load test results.',
      )
    } finally {
      setResultsLoading(false)
    }
  }, [])

  const runTests = async () => {
  if (isRunning) return

  setIsRunning(true)
  setRunError('')
  setRunResult(null)

  try {
    const csrfCookie = document.cookie
      .split('; ')
      .find((cookie) => cookie.startsWith('csrftoken='))

    const csrfToken = csrfCookie
      ? decodeURIComponent(csrfCookie.split('=').slice(1).join('='))
      : ''

    if (!csrfToken) {
      throw new Error(
        'CSRF token not found. Please refresh Django Admin and sign in again.',
      )
    }

    const response = await fetch('/api/qa/run/', {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken,
      },
    })

    const contentType = response.headers.get('content-type') || ''

    if (!contentType.includes('application/json')) {
      throw new Error('Authentication failed. Please sign in through Django Admin.')
    }

    const data: RunResponse = await response.json()

    if (!response.ok) {
      throw new Error(data.message || `QA runner returned HTTP ${response.status}`)
    }

    setRunResult(data)

    await loadOverview()
    await loadTestResults()
  } catch (err) {
    setRunError(
      err instanceof Error ? err.message : 'Unable to execute QA tests.',
    )
  } finally {
    setIsRunning(false)
  }
}

  const loadCoverage = useCallback(async () => {
    setCoverageLoading(true)
    setCoverageError('')

    try {
      const response = await fetch('/api/qa/coverage/', {
        credentials: 'include',
      })

      const contentType = response.headers.get('content-type') || ''

      if (!contentType.includes('application/json')) {
        throw new Error('Authentication failed. Please sign in through Django Admin.')
      }

      const data: CoverageResponse = await response.json()

      if (!response.ok) {
        throw new Error(data.message || `Coverage API returned HTTP ${response.status}`)
      }

      setCoverageReport(data)
    } catch (err) {
      setCoverageError(
        err instanceof Error
          ? err.message
          : 'Unable to load coverage report.',
      )
    } finally {
      setCoverageLoading(false)
    }
  }, [])

  const loadExecutionHistory = useCallback(async () => {
    setHistoryLoading(true)
    setHistoryError('')

    try {
      const response = await fetch('/api/qa/history/', {
        credentials: 'include',
      })

      const contentType = response.headers.get('content-type') || ''

      if (!contentType.includes('application/json')) {
        throw new Error('Authentication failed. Please sign in through Django Admin.')
      }

      const data: ExecutionHistoryResponse = await response.json()

      if (!response.ok) {
        throw new Error(data.message || `History API returned HTTP ${response.status}`)
      }

      setExecutionHistory(data)
    } catch (err) {
      setHistoryError(
        err instanceof Error ? err.message : 'Unable to load execution history.'
      )
    } finally {
      setHistoryLoading(false)
    }
}, [])

  const loadReports = useCallback(async () => {
    setReportsLoading(true)
    setReportsError('')

    try {
      const response = await fetch('/api/qa/reports/', {
        credentials: 'include',
      })

      const contentType = response.headers.get('content-type') || ''

      if (!contentType.includes('application/json')) {
        throw new Error('Authentication failed. Please sign in through Django Admin.')
      }

      const data: ReportsResponse = await response.json()

      if (!response.ok) {
        throw new Error(data.message || `Reports API returned HTTP ${response.status}`)
      }

      setReports(data)
    } catch (err) {
      setReportsError(
        err instanceof Error ? err.message : 'Unable to load reports.'
      )
    } finally {
      setReportsLoading(false)
    }
}, [])

  useEffect(() => {
    void loadOverview()

    const interval = window.setInterval(() => {
      void loadOverview()
    }, 10000)

    return () => window.clearInterval(interval)
  }, [loadOverview])

    useEffect(() => {
    if (activePage === 'Test Results') {
      void loadTestResults()
    }
  }, [activePage, loadTestResults])


  useEffect(() => {
    if (activePage === 'Coverage') {
      void loadCoverage()
    }
  }, [activePage, loadCoverage])

  useEffect(() => {
    if (activePage === 'Execution History') {
      void loadExecutionHistory()
    }
  }, [activePage, loadExecutionHistory])

  useEffect(() => {
    if (activePage === 'Reports') {
      void loadReports()
    }
  }, [activePage, loadReports])

  const stats = overview?.statistics
  const chartData = [
    { name: 'Passed', value: stats?.passed ?? 0, color: '#22c58b' },
    { name: 'Failed', value: stats?.failed ?? 0, color: '#f05b67' },
    { name: 'Errors', value: stats?.errors ?? 0, color: '#f59e0b' },
    { name: 'Skipped', value: stats?.skipped ?? 0, color: '#718096' },
  ].filter((item) => item.value > 0)

  const coverageData = [
    { name: 'Covered', value: overview?.coverage ?? 0 },
    { name: 'Remaining', value: 100 - (overview?.coverage ?? 0) },
  ]

  const formattedDate = overview?.last_execution
    ? new Date(overview.last_execution).toLocaleString()
    : 'No execution recorded'

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={23} /></div>
          <div>
            <h1>PORTFLOW<span>QA</span></h1>
            <p>QUALITY ASSURANCE</p>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-item ${activePage === label ? 'active' : ''}`}
              onClick={() => setActivePage(label)}
            >
              <Icon size={18} />
              <span>{label}</span>
              {label === 'Overview' && <span className="nav-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="environment-card">
            <div className="environment-heading">
              <span className="online-dot" />
              LOCAL ENVIRONMENT
            </div>
            <p>Development workspace</p>
            <span>127.0.0.1:8000</span>
          </div>
          <button className="nav-item">
            <Settings size={18} />
            <span>Settings</span>
          </button>
          <button className="nav-item">
            <CircleHelp size={18} />
            <span>Help & documentation</span>
          </button>
          <div className="sidebar-footer">PORTFLOW QA CONSOLE · v1.0</div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">
            <span>PortFlow QA</span>
            <span className="breadcrumb-separator">/</span>
            <strong>{activePage}</strong>
          </div>
          <div className="topbar-actions">
            <div className="system-status">
              <span className="online-dot" />
              Local system
            </div>
            <div className="user-avatar">QA</div>
            <ChevronDown size={15} className="muted-icon" />
          </div>
        </header>

        <div className="page-content">
          <section className="page-heading">
            <div>
              <div className="eyebrow"><Activity size={14} /> TEST AUTOMATION PLATFORM</div>
              <h2>{activePage === 'Overview' ? 'Quality overview' : activePage}</h2>
              <p>
                Monitor your PortFlow application quality, test execution and code coverage.
              </p>
            </div>
            <button className="refresh-button" onClick={() => void loadOverview()}>
              <RefreshCw size={16} />
              Refresh data
            </button>
          </section>

          {activePage === 'Test Runner' ? (

            <section className="panel" style={{ padding: '28px' }}>

              <div className="panel-heading">
                <div>
                  <h3>Automated Test Execution</h3>
                  <p>Execute the PortFlow automated pytest suite.</p>
                </div>

                <span className={`status-pill ${isRunning ? 'neutral' : 'success'}`}>
                  <span className="status-dot" />
                  {isRunning ? 'Running' : 'Ready'}
                </span>
              </div>

              <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '14px',
                margin: '28px 0',
                flexWrap: 'wrap',
              }}>
                <button
                  className="refresh-button"
                  onClick={() => void runTests()}
                  disabled={isRunning}
                  style={{ opacity: isRunning ? 0.6 : 1 }}
                >
                  {isRunning ? (
                    <RefreshCw size={17} />
                  ) : (
                    <Play size={17} />
                  )}

                  {isRunning ? 'Executing tests...' : 'Run All Tests'}
                </button>

                <span style={{ color: '#91a0b7', fontSize: '13px' }}>
                  Command: python -m qa.runner
                </span>
              </div>

              {isRunning && (
                <div className="error-banner" style={{ marginBottom: '20px' }}>
                  <Activity size={19} />
                  <div>
                    <strong>Test execution in progress</strong>
                    <p>Please wait while the automated test suite completes.</p>
                  </div>
                </div>
              )}

              {runError && (
                <div className="error-banner" style={{ marginBottom: '20px' }}>
                  <AlertCircle size={19} />
                  <div>
                    <strong>Execution issue</strong>
                    <p>{runError}</p>
                  </div>
                </div>
              )}

              {runResult && (
                <>
                  <div style={{
                    padding: '20px',
                    marginBottom: '22px',
                    border: '1px solid #34435a',
                    borderRadius: '12px',
                  }}>
                    <h3 style={{ marginTop: 0 }}>Execution result</h3>

                    <div className="execution-breakdown">
                      <Breakdown
                        label="Total"
                        value={runResult.statistics?.total ?? 0}
                        color="gray"
                      />
                      <Breakdown
                        label="Passed"
                        value={runResult.statistics?.passed ?? 0}
                        color="green"
                      />
                      <Breakdown
                        label="Failed"
                        value={runResult.statistics?.failed ?? 0}
                        color="red"
                      />
                      <Breakdown
                        label="Errors"
                        value={runResult.statistics?.errors ?? 0}
                        color="orange"
                      />
                      <Breakdown
                        label="Skipped"
                        value={runResult.statistics?.skipped ?? 0}
                        color="gray"
                      />
                    </div>

                    <div className="execution-meta" style={{ marginTop: '20px' }}>
                      <div>
                        <Timer size={16} />
                        <span>Duration</span>
                        <strong>
                          {runResult.duration_seconds != null
                            ? `${runResult.duration_seconds}s`
                            : '—'}
                        </strong>
                      </div>

                      <div>
                        <Gauge size={16} />
                        <span>Coverage</span>
                        <strong>
                          {runResult.coverage != null
                            ? `${runResult.coverage}%`
                            : '—'}
                        </strong>
                      </div>

                      <div>
                        <Code2 size={16} />
                        <span>Exit code</span>
                        <strong>{runResult.exit_code ?? '—'}</strong>
                      </div>
                    </div>

                    <p style={{ marginBottom: 0, marginTop: '18px' }}>
                      <strong>Status: </strong>
                      {runResult.status}
                      {' — '}
                      {runResult.message}
                    </p>
                  </div>

                  <div>
                    <h3>
                      <Terminal size={17} style={{ verticalAlign: 'middle' }} />
                      {' '}Test execution output
                    </h3>

                    <pre style={{
                      background: '#080e19',
                      color: '#cbd5e1',
                      padding: '20px',
                      borderRadius: '10px',
                      overflowX: 'auto',
                      maxHeight: '450px',
                      overflowY: 'auto',
                      fontSize: '12px',
                      lineHeight: 1.7,
                      whiteSpace: 'pre-wrap',
                      overflowWrap: 'anywhere',
                    }}>
                      {runResult.output || 'No output returned.'}
                    </pre>
                  </div>
                </>
              )}

              {!runResult && !runError && !isRunning && (
                <div className="empty-state">
                  Ready to execute the PortFlow automated test suite.
                </div>
              )}

            </section>

              ) : activePage === 'Test Results' ? (

            <section>
              {resultsError && (
                <div className="error-banner">
                  <AlertCircle size={19} />
                  <div>
                    <strong>Unable to load results</strong>
                    <p>{resultsError}</p>
                  </div>
                </div>
              )}

              <div className="metrics-grid">
                <MetricCard
                  label="Total tests"
                  value={testResults?.statistics?.total ?? 0}
                  detail="Collected test cases"
                  icon={<FlaskConical />}
                  accent="blue"
                />

                <MetricCard
                  label="Passed"
                  value={testResults?.statistics?.passed ?? 0}
                  detail="Successfully completed"
                  icon={<CheckCircle2 />}
                  accent="green"
                />

                <MetricCard
                  label="Failed"
                  value={testResults?.statistics?.failed ?? 0}
                  detail="Assertion failures"
                  icon={<XCircle />}
                  accent="red"
                />

                <MetricCard
                  label="Errors"
                  value={testResults?.statistics?.errors ?? 0}
                  detail="Execution errors"
                  icon={<AlertCircle />}
                  accent="purple"
                />
              </div>

              <div className="panel" style={{ padding: '24px', marginTop: '24px' }}>
                <div className="panel-heading">
                  <div>
                    <h3>Individual test cases</h3>
                    <p>
                      Detailed results from the latest pytest execution.
                    </p>
                  </div>

                  <button
                    className="refresh-button"
                    onClick={() => void loadTestResults()}
                    disabled={resultsLoading}
                  >
                    <RefreshCw size={16} />
                    {resultsLoading ? 'Loading...' : 'Refresh results'}
                  </button>
                </div>

                <div style={{
                  display: 'flex',
                  gap: '12px',
                  margin: '24px 0',
                  flexWrap: 'wrap',
                }}>
                  <div style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '10px',
                    flex: '1',
                    minWidth: '220px',
                    background: '#080e19',
                    border: '1px solid #34435a',
                    borderRadius: '9px',
                    padding: '0 13px',
                  }}>
                    <Search size={17} color="#91a0b7" />

                    <input
                      value={searchTerm}
                      onChange={(event) => setSearchTerm(event.target.value)}
                      placeholder="Search test cases..."
                      style={{
                        background: 'transparent',
                        border: 'none',
                        outline: 'none',
                        color: '#e2e8f0',
                        padding: '12px 0',
                        width: '100%',
                      }}
                    />
                  </div>

                  <select
                    value={statusFilter}
                    onChange={(event) => setStatusFilter(event.target.value)}
                    style={{
                      background: '#080e19',
                      border: '1px solid #34435a',
                      borderRadius: '9px',
                      color: '#e2e8f0',
                      padding: '0 14px',
                      minWidth: '150px',
                    }}
                  >
                    <option value="all">All statuses</option>
                    <option value="passed">Passed</option>
                    <option value="failed">Failed</option>
                    <option value="error">Errors</option>
                    <option value="skipped">Skipped</option>
                  </select>
                </div>

                {resultsLoading && !testResults ? (
                  <div className="empty-state">
                    Loading individual test results...
                  </div>
                ) : testResults && testResults.results.length > 0 ? (

                  <div style={{ overflowX: 'auto' }}>
                    {(() => {
                      const filteredResults = testResults.results.filter((test) => {
                        const matchesSearch =
                          test.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                          test.classname.toLowerCase().includes(searchTerm.toLowerCase())

                        const matchesStatus =
                          statusFilter === 'all' || test.status === statusFilter

                        return matchesSearch && matchesStatus
                      })

                      return (
                        <>
                          <div style={{
                            color: '#91a0b7',
                            fontSize: '13px',
                            marginBottom: '14px',
                          }}>
                            Showing {filteredResults.length} of {testResults.total} test cases
                          </div>

                          {filteredResults.length > 0 ? (
                            <table style={{
                              width: '100%',
                              borderCollapse: 'collapse',
                              textAlign: 'left',
                              minWidth: '650px',
                            }}>
                              <thead>
                                <tr style={{
                                  color: '#91a0b7',
                                  fontSize: '12px',
                                  borderBottom: '1px solid #34435a',
                                }}>
                                  <th style={{ padding: '14px 10px' }}>Test name</th>
                                  <th style={{ padding: '14px 10px' }}>Duration</th>
                                  <th style={{ padding: '14px 10px' }}>Status</th>
                                  <th style={{ padding: '14px 10px' }}>Details</th>
                                </tr>
                              </thead>

                              <tbody>
                                {filteredResults.map((test) => {
                                  const originalIndex = testResults.results.indexOf(test)
                                  const isExpanded = expandedTest === originalIndex

                                  const statusColors: Record<string, string> = {
                                    passed: '#22c58b',
                                    failed: '#f05b67',
                                    error: '#f59e0b',
                                    skipped: '#91a0b7',
                                  }

                                  return (
                                    <>
                                      <tr
                                        key={originalIndex}
                                        style={{
                                          borderBottom: '1px solid #273246',
                                        }}
                                      >
                                        <td style={{ padding: '16px 10px' }}>
                                          <strong style={{ color: '#e2e8f0' }}>
                                            {test.name}
                                          </strong>
                                          <div style={{
                                            color: '#718096',
                                            fontSize: '11px',
                                            marginTop: '5px',
                                          }}>
                                            {test.classname}
                                          </div>
                                        </td>

                                        <td style={{
                                          padding: '16px 10px',
                                          color: '#cbd5e1',
                                          fontSize: '13px',
                                        }}>
                                          {test.duration_seconds.toFixed(3)}s
                                        </td>

                                        <td style={{ padding: '16px 10px' }}>
                                          <span style={{
                                            color: statusColors[test.status],
                                            background: `${statusColors[test.status]}18`,
                                            padding: '6px 10px',
                                            borderRadius: '20px',
                                            fontSize: '11px',
                                            fontWeight: 700,
                                            textTransform: 'uppercase',
                                          }}>
                                            {test.status}
                                          </span>
                                        </td>

                                        <td style={{ padding: '16px 10px' }}>
                                          <button
                                            onClick={() =>
                                              setExpandedTest(
                                                isExpanded ? null : originalIndex,
                                              )
                                            }
                                            style={{
                                              background: 'transparent',
                                              border: 'none',
                                              color: '#91a0b7',
                                              cursor: 'pointer',
                                              display: 'flex',
                                              alignItems: 'center',
                                              gap: '6px',
                                            }}
                                          >
                                            {isExpanded ? 'Hide' : 'View'}
                                            <ChevronDown
                                              size={15}
                                              style={{
                                                transform: isExpanded
                                                  ? 'rotate(180deg)'
                                                  : 'rotate(0deg)',
                                              }}
                                            />
                                          </button>
                                        </td>
                                      </tr>

                                      {isExpanded && (
                                        <tr key={`${originalIndex}-details`}>
                                          <td
                                            colSpan={4}
                                            style={{
                                              padding: '18px',
                                              background: '#080e19',
                                            }}
                                          >
                                            {test.message && (
                                              <p style={{ color: '#f59e0b' }}>
                                                {test.message}
                                              </p>
                                            )}

                                            <pre style={{
                                              color: '#cbd5e1',
                                              fontSize: '12px',
                                              whiteSpace: 'pre-wrap',
                                              overflowWrap: 'anywhere',
                                              margin: 0,
                                            }}>
                                              {test.details ||
                                                'No additional details. Test completed successfully.'}
                                            </pre>
                                          </td>
                                        </tr>
                                      )}
                                    </>
                                  )
                                })}
                              </tbody>
                            </table>
                          ) : (
                            <div className="empty-state">
                              No test cases match your search or status filter.
                            </div>
                          )}
                        </>
                      )
                    })()}
                  </div>

                ) : (
                  <div className="empty-state">
                    No test results available. Run the automated test suite first.
                  </div>
                )}
              </div>
            </section>

            ) : activePage === 'Coverage' ? (

            <div>
              {coverageError && (
                <div className="error-banner">
                  <AlertCircle size={19} />
                  <div>
                    <strong>Coverage loading issue</strong>
                    <p>{coverageError}</p>
                  </div>
                </div>
              )}

              {coverageLoading && !coverageReport ? (
                <div className="panel empty-state">
                  Loading coverage report...
                </div>
              ) : coverageReport ? (
                <>
                  <section className="metrics-grid">
                    <MetricCard
                      label="Overall coverage"
                      value={`${coverageReport.summary.percent_covered.toFixed(2)}%`}
                      detail="Latest measured coverage"
                      icon={<Gauge />}
                      accent="purple"
                    />

                    <MetricCard
                      label="Total statements"
                      value={coverageReport.summary.statements}
                      detail="Measured source statements"
                      icon={<Code2 />}
                      accent="blue"
                    />

                    <MetricCard
                      label="Covered statements"
                      value={coverageReport.summary.covered}
                      detail="Successfully executed"
                      icon={<CheckCircle2 />}
                      accent="green"
                    />

                    <MetricCard
                      label="Missing statements"
                      value={coverageReport.summary.missing}
                      detail="Not executed by tests"
                      icon={<AlertCircle />}
                      accent="red"
                    />
                  </section>

                  <section className="panel" style={{ marginBottom: '24px' }}>
                    <div className="panel-heading">
                      <div>
                        <h3>Overall coverage progress</h3>
                        <p>
                          {coverageReport.summary.covered} of{' '}
                          {coverageReport.summary.statements} statements covered
                        </p>
                      </div>

                      <strong style={{ color: '#8b9fff', fontSize: '22px' }}>
                        {coverageReport.summary.percent_covered.toFixed(2)}%
                      </strong>
                    </div>

                    <div style={{
                      height: '12px',
                      background: '#273246',
                      borderRadius: '20px',
                      overflow: 'hidden',
                      marginTop: '22px',
                    }}>
                      <div style={{
                        width: `${Math.min(100, Math.max(0, coverageReport.summary.percent_covered))}%`,
                        height: '100%',
                        background: '#6485f5',
                        borderRadius: '20px',
                        transition: 'width 0.4s ease',
                      }} />
                    </div>
                  </section>

                  <section className="panel">
                    <div className="panel-heading">
                      <div>
                        <h3>File-level coverage</h3>
                        <p>
                          Detailed coverage statistics for {coverageReport.total_files} files.
                        </p>
                      </div>

                      <button
                        className="refresh-button"
                        onClick={() => void loadCoverage()}
                        disabled={coverageLoading}
                      >
                        <RefreshCw size={15} />
                        {coverageLoading ? 'Refreshing...' : 'Refresh coverage'}
                      </button>
                    </div>

                    <div style={{ overflowX: 'auto' }}>
                      <table style={{
                        width: '100%',
                        borderCollapse: 'collapse',
                        textAlign: 'left',
                        fontSize: '13px',
                      }}>
                        <thead>
                          <tr style={{ color: '#91a0b7', borderBottom: '1px solid #34435a' }}>
                            <th style={{ padding: '14px 10px' }}>Source file</th>
                            <th style={{ padding: '14px 10px' }}>Statements</th>
                            <th style={{ padding: '14px 10px' }}>Covered</th>
                            <th style={{ padding: '14px 10px' }}>Missing</th>
                            <th style={{ padding: '14px 10px' }}>Coverage</th>
                            <th style={{ padding: '14px 10px' }}>Missing lines</th>
                          </tr>
                        </thead>

                        <tbody>
                          {coverageReport.files.map((file) => (
                            <tr
                              key={file.path}
                              style={{ borderBottom: '1px solid #273246' }}
                            >
                              <td style={{ padding: '15px 10px', color: '#dbe5f5' }}>
                                <strong>{file.path.replaceAll('\\', '/')}</strong>
                              </td>

                              <td style={{ padding: '15px 10px' }}>
                                {file.statements}
                              </td>

                              <td style={{ padding: '15px 10px', color: '#22c58b' }}>
                                {file.covered}
                              </td>

                              <td style={{ padding: '15px 10px', color: '#f05b67' }}>
                                {file.missing}
                              </td>

                              <td style={{ padding: '15px 10px' }}>
                                <span className={`status-pill ${
                                  file.percent_covered >= 90
                                    ? 'success'
                                    : file.percent_covered >= 50
                                      ? 'neutral'
                                      : 'danger'
                                }`}>
                                  {file.percent_covered.toFixed(1)}%
                                </span>
                              </td>

                              <td style={{
                                padding: '15px 10px',
                                color: '#91a0b7',
                                maxWidth: '220px',
                                overflowWrap: 'anywhere',
                              }}>
                                {file.missing_lines.length > 0
                                  ? file.missing_lines.join(', ')
                                  : '—'}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </section>
                </>
              ) : (
                <div className="panel empty-state">
                  No coverage report available. Run the automated test suite first.
                </div>
              )}
            </div>
            ) : activePage === 'Execution History' ? (
            <section>
              {historyError && (
                <div className="error-banner">
                  {historyError}
                </div>
              )}

              <section className="metrics-grid">
                <MetricCard
                  label="Recorded Executions"
                  value={executionHistory?.total ?? 0}
                  detail="Saved QA runs"
                  icon={<Clock3 size={20} />}
                  accent="#3b82f6"
                />
              </section>

              <section className="panel">
                <div className="panel-heading">
                  <div>
                    <h2>Execution History</h2>
                    <p>Previous automated test executions</p>
                  </div>

                  <button
                    className="secondary-button"
                    onClick={() => void loadExecutionHistory()}
                    disabled={historyLoading}
                  >
                    <RefreshCw size={16} />
                    {historyLoading ? 'Refreshing...' : 'Refresh'}
                  </button>
                </div>

                {historyLoading && !executionHistory ? (
                  <p>Loading execution history...</p>
                ) : executionHistory?.history.length ? (
                  <div className="table-container">
                    <table>
                      <thead>
                        <tr>
                          <th>Run ID</th>
                          <th>Status</th>
                          <th>Executed</th>
                          <th>Duration</th>
                          <th>Tests</th>
                          <th>Coverage</th>
                          <th>Exit Code</th>
                        </tr>
                      </thead>

                      <tbody>
                        {executionHistory.history.map((run) => (
                          <tr key={run.id}>
                            <td>{run.id}</td>

                            <td>
                              <span
                                style={{
                                  color: run.status === 'passed' ? '#22c58b' : '#f05b67',
                                  fontWeight: 600,
                                }}
                              >
                                {run.status.toUpperCase()}
                              </span>
                            </td>

                            <td>
                              {run.finished_at
                                ? new Date(run.finished_at).toLocaleString()
                                : run.started_at
                                  ? new Date(run.started_at).toLocaleString()
                                  : '—'}
                            </td>

                            <td>
                              {run.duration_seconds != null
                                ? `${run.duration_seconds.toFixed(2)}s`
                                : '—'}
                            </td>

                            <td>
                              {run.test_summary.total > 0
                                ? `${run.test_summary.passed}/${run.test_summary.total} passed`
                                : 'Not recorded'}
                            </td>

                            <td>
                              {run.coverage != null ? `${run.coverage}%` : '—'}
                            </td>

                            <td>{run.exit_code ?? '—'}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <p>No execution history is available yet. Run the test suite first.</p>
                )}
              </section>
            </section>

            ) : activePage === 'Reports' ? (
              <section>
                {reportsError && (
                  <div className="error-banner">
                    {reportsError}
                  </div>
                )}

                <section className="panel">
                  <div className="panel-heading">
                    <div>
                      <h2>Available Reports</h2>
                      <p>Download generated PortFlow QA reports and test artifacts.</p>
                    </div>

                    <button
                      className="secondary-button"
                      onClick={() => void loadReports()}
                      disabled={reportsLoading}
                    >
                      <RefreshCw size={16} />
                      {reportsLoading ? 'Refreshing...' : 'Refresh'}
                    </button>
                  </div>

                  {reportsLoading && !reports ? (
                    <p>Loading available reports...</p>
                  ) : reports?.reports.length ? (
                    <div className="table-container">
                      <table>
                        <thead>
                          <tr>
                            <th>Report</th>
                            <th>Filename</th>
                            <th>Size</th>
                            <th>Last Modified</th>
                            <th>Status</th>
                            <th>Action</th>
                          </tr>
                        </thead>

                        <tbody>
                          {reports.reports.map((report) => (
                            <tr key={report.filename}>
                              <td>
                                <strong>{report.title}</strong>
                              </td>

                              <td>{report.filename}</td>

                              <td>
                                {report.available
                                  ? `${(report.size_bytes / 1024).toFixed(2)} KB`
                                  : '—'}
                              </td>

                              <td>
                                {report.last_modified
                                  ? new Date(
                                      report.last_modified * 1000
                                    ).toLocaleString()
                                  : '—'}
                              </td>

                              <td>
                                <span
                                  style={{
                                    color: report.available ? '#22c58b' : '#f05b67',
                                    fontWeight: 600,
                                  }}
                                >
                                  {report.available ? 'AVAILABLE' : 'MISSING'}
                                </span>
                              </td>

                              <td>
                                {report.available ? (
                                  <a
                                    className="secondary-button"
                                    href={`/api/qa/reports/download/${
                                      report.filename === 'latest.json'
                                        ? 'execution'
                                        : report.filename === 'latest-junit.xml'
                                          ? 'junit'
                                          : report.filename === 'coverage.json'
                                            ? 'coverage'
                                            : 'htmlcov'
                                    }/`}
                                  >
                                    Download
                                  </a>
                                ) : (
                                  'Unavailable'
                                )}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <p>No QA reports are available.</p>
                  )}
                </section>
              </section>

          ) : activePage !== 'Overview' ? (

            <section className="panel placeholder-panel">
              <div className="placeholder-icon">
                <Code2 size={27} />
              </div>
              <h3>{activePage} module</h3>
              <p>This section is planned for the next development stage.</p>
              <button
                className="secondary-button"
                onClick={() => setActivePage('Overview')}
              >
                Return to overview
              </button>
            </section>

          ) : (
            <>
              {error && (
                <div className="error-banner">
                  <AlertCircle size={19} />
                  <div>
                    <strong>Connection or authentication issue</strong>
                    <p>{error}</p>
                    {error.includes('sign in') || error.includes('login') ? (
                      <a href="/admin/login/?next=/api/qa/overview/">
                        Sign in through Django Admin
                      </a>
                    ) : null}
                  </div>
                </div>
              )}

              <section className="metrics-grid">
                <MetricCard
                  label="Total tests"
                  value={loading && !overview ? '—' : stats?.total ?? 0}
                  detail="Collected test cases"
                  icon={<FlaskConical />}
                  accent="blue"
                />
                <MetricCard
                  label="Passed tests"
                  value={loading && !overview ? '—' : stats?.passed ?? 0}
                  detail="Successfully completed"
                  icon={<CheckCircle2 />}
                  accent="green"
                />
                <MetricCard
                  label="Failed tests"
                  value={loading && !overview ? '—' : (stats?.failed ?? 0) + (stats?.errors ?? 0)}
                  detail="Failures and errors"
                  icon={<XCircle />}
                  accent="red"
                />
                <MetricCard
                  label="Code coverage"
                  value={overview?.coverage == null ? '—' : `${overview.coverage}%`}
                  detail="Latest measured coverage"
                  icon={<Gauge />}
                  accent="purple"
                />
              </section>

              <section className="dashboard-grid">
                <div className="panel execution-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Latest test execution</h3>
                      <p>Most recent automated QA run</p>
                    </div>
                    <span className={`status-pill ${overview?.status === 'passed' ? 'success' : overview?.status === 'failed' ? 'danger' : 'neutral'}`}>
                      <span className="status-dot" />
                      {overview?.status ?? 'Loading'}
                    </span>
                  </div>

                  <div className="execution-result">
                    <div className={`result-icon ${overview?.status === 'passed' ? 'success-bg' : 'failure-bg'}`}>
                      {overview?.status === 'passed' ? <CheckCircle2 size={27} /> : <Terminal size={27} />}
                    </div>
                    <div>
                      <h4>{overview?.status === 'passed' ? 'All tests passed' : 'Execution summary'}</h4>
                      <p>{overview?.message ?? 'Latest recorded test execution'}</p>
                    </div>
                  </div>

                  <div className="execution-breakdown">
                    <Breakdown label="Passed" value={stats?.passed ?? 0} color="green" />
                    <Breakdown label="Failed" value={stats?.failed ?? 0} color="red" />
                    <Breakdown label="Errors" value={stats?.errors ?? 0} color="orange" />
                    <Breakdown label="Skipped" value={stats?.skipped ?? 0} color="gray" />
                  </div>

                  <div className="execution-meta">
                    <div><Timer size={16} /><span>Duration</span><strong>{overview?.duration_seconds != null ? `${overview.duration_seconds}s` : '—'}</strong></div>
                    <div><Clock3 size={16} /><span>Last run</span><strong>{formattedDate}</strong></div>
                    <div><Code2 size={16} /><span>Exit code</span><strong>{overview?.exit_code ?? '—'}</strong></div>
                  </div>
                </div>

                <div className="panel coverage-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Code coverage</h3>
                      <p>Latest measured source coverage</p>
                    </div>
                    <FileBarChart size={19} className="muted-icon" />
                  </div>
                  <div className="coverage-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={coverageData}
                          dataKey="value"
                          nameKey="name"
                          innerRadius={67}
                          outerRadius={88}
                          startAngle={90}
                          endAngle={-270}
                          stroke="none"
                          paddingAngle={2}
                        >
                          <Cell fill="#6485f5" />
                          <Cell fill="#273246" />
                        </Pie>
                        <Tooltip
                          formatter={(value) => `${value}%`}
                          contentStyle={{
                            background: '#151f30',
                            border: '1px solid #34435a',
                            borderRadius: '9px',
                            color: '#fff',
                          }}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="coverage-center">
                      <strong>{overview?.coverage == null ? '—' : `${overview.coverage}%`}</strong>
                      <span>Covered</span>
                    </div>
                  </div>
                  <div className="coverage-legend">
                    <span><i className="legend-blue" /> Covered</span>
                    <span><i className="legend-dark" /> Remaining</span>
                  </div>
                  <div className="coverage-note">
                    Coverage is calculated from the latest pytest-cov report.
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="panel results-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Test result distribution</h3>
                      <p>Breakdown of the latest test suite</p>
                    </div>
                    <span className="subtle-tag">LATEST RUN</span>
                  </div>
                  {chartData.length > 0 ? (
                    <div className="distribution-chart">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie data={chartData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={85} innerRadius={52} paddingAngle={4}>
                            {chartData.map((item) => <Cell key={item.name} fill={item.color} />)}
                          </Pie>
                          <Tooltip />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="empty-state">No test results available yet.</div>
                  )}
                  <div className="distribution-legend">
                    {[
                      ['Passed', stats?.passed ?? 0, 'green'],
                      ['Failed', stats?.failed ?? 0, 'red'],
                      ['Errors', stats?.errors ?? 0, 'orange'],
                      ['Skipped', stats?.skipped ?? 0, 'gray'],
                    ].map(([label, value, color]) => (
                      <div key={String(label)}>
                        <span className={`legend-indicator ${color}`} />
                        <span>{label}</span>
                        <strong>{value}</strong>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="panel system-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>System information</h3>
                      <p>QA environment status</p>
                    </div>
                    <Activity size={19} className="muted-icon" />
                  </div>
                  <div className="system-row">
                    <span>Project</span><strong>PortFlow</strong>
                  </div>
                  <div className="system-row">
                    <span>Backend</span><strong className="system-online">Django API <i /></strong>
                  </div>
                  <div className="system-row">
                    <span>Test framework</span><strong>Pytest</strong>
                  </div>
                  <div className="system-row">
                    <span>Database</span><strong>PostgreSQL</strong>
                  </div>
                  <div className="system-row">
                    <span>Frontend</span><strong>React + TypeScript</strong>
                  </div>
                  <div className="system-row">
                    <span>Auto refresh</span><strong>Every 10 seconds</strong>
                  </div>
                </div>
              </section>

              <div className="dashboard-footer">
                <span><span className="online-dot" /> {lastUpdated ? `Updated ${lastUpdated.toLocaleTimeString()}` : 'Waiting for data'}</span>
                <span>PortFlow Quality Assurance Platform</span>
              </div>
            </>
          )}
        </div>
      </main>
    </div>
  )
}

function MetricCard({
  label,
  value,
  detail,
  icon,
  accent,
}: {
  label: string
  value: string | number
  detail: string
  icon: ReactNode
  accent: string
}) {
  return (
    <div className="metric-card">
      <div className={`metric-icon ${accent}`}>{icon}</div>
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
      <div className="metric-detail">{detail}</div>
      <ArrowUpRight className="metric-arrow" size={17} />
    </div>
  )
}

function Breakdown({
  label,
  value,
  color,
}: {
  label: string
  value: number
  color: string
}) {
  return (
    <div className="breakdown-item">
      <span className={`legend-indicator ${color}`} />
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

export default App
