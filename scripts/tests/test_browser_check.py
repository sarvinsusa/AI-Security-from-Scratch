import http.client
from http.server import HTTPServer
import json
from pathlib import Path
import re
import threading
import unittest

from browser_check import (
    AUTHORIZATION, DIRECT_INJECTION,
    INDIRECT_INJECTION, SPOTLIGHTING,
    GUARDRAILS,
    RATE_CONTROLS, TIME_REPLAY, CourseHandler, THREAT_MODEL,
)


class QuietCourseHandler(CourseHandler):
    def log_message(self, format, *args):
        pass


class CourseSiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = HTTPServer(("127.0.0.1", 0), QuietCourseHandler)
        worker = threading.Thread(target=server.serve_forever)
        worker.start()
        cls.port = server.server_port
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(worker.join)
        cls.addClassCleanup(server.shutdown)

    def request(self, path, method="GET", **headers):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, headers=headers)
            response = connection.getresponse()
            return response.status, response.read().decode("utf-8")
        finally:
            connection.close()

    def test_catalog_links_to_rendered_threat_model_lesson(self):
        status, catalog = self.request("/catalog")
        self.assertEqual(status, 200)
        self.assertIn(f'href="{THREAT_MODEL.url}"', catalog)
        status, lesson = self.request(THREAT_MODEL.url)
        self.assertEqual(status, 200)
        self.assertIn("<h1>Threat Model an AI App</h1>", lesson)
        self.assertIn("<table>", lesson)
        self.assertIn("Post-lesson quiz", lesson)

    def test_homepage_shows_attack_demo_and_local_challenge(self):
        status, home = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn("The prompt is not the permission.", home)
        self.assertIn("No delete capability for this request.", home)
        self.assertIn('id="challenge-form"', home)
        self.assertIn("stored locally, not securely graded", home)

    def test_homepage_recommends_a_guided_route_before_the_catalog(self):
        status, home = self.request("/")
        self.assertEqual(status, 200)
        route = 'href="/learning-paths#secure-agents-and-tools"'
        self.assertIn('class="button primary" href="#learning-paths"', home)
        self.assertIn(route, home)
        self.assertLess(home.index(route), home.index('id="curriculum"'))

    def test_route_details_separate_project_and_lesson_deliverables(self):
        status, paths = self.request("/learning-paths")
        self.assertEqual(status, 200)
        agents = paths.split('id="secure-agents-and-tools"', 1)[1].split("</article>", 1)[0]
        self.assertIn("Recommended route", agents)
        self.assertIn("Estimated effort:", agents)
        self.assertIn("12h staged project", agents)
        self.assertIn('href="/learn/agents-tools-and-mcp/tool-call-firewall?path=secure-agents-and-tools" data-route-action', agents)
        self.assertIn('data-route-lesson="/learn/rag-security/permission-aware-retrieval"', agents)
        self.assertIn('data-route-lesson="/learn/red-teaming-and-evals/attack-success-rate-harness"', agents)
        self.assertIn('href="/projects/secure-agent-capstone" data-route-deliverable', agents)
        foundations = paths.split('id="ai-engineering-foundations"', 1)[1].split("</article>", 1)[0]
        self.assertIn("Final deliverable:", foundations)
        self.assertIn("/agent-loop-and-tool-calling#artifacts", foundations)
        self.assertNotIn("/projects/", foundations)

    def test_route_lessons_offer_contextual_navigation_and_lab_jump(self):
        url = "/learn/agents-tools-and-mcp/request-bound-approvals"
        status, lesson = self.request(f"{url}?path=secure-agents-and-tools")
        self.assertEqual(status, 200)
        self.assertIn('data-lesson-route="secure-agents-and-tools"', lesson)
        self.assertIn('/detect-suspicious-ai-tool-traces?path=secure-agents-and-tools', lesson)
        self.assertIn('id="curriculum-navigation"', lesson)
        self.assertIn('<summary>Lessons in this phase</summary>', lesson)
        self.assertIn('>Jump to local lab steps</a>', lesson)
        self.assertIn('class="quiz-rationale" hidden', lesson)
        self.assertIn("does not authorize different arguments", lesson)

    def test_project_stage_links_reach_guides_with_grader_commands(self):
        status, project = self.request("/projects/secure-agent-capstone")
        self.assertEqual(status, 200)
        self.assertIn('href="#stage-03-dispatch-once"', project)
        self.assertIn('id="stage-03-dispatch-once"', project)
        self.assertIn("verified absence", project)
        stage = project.split('id="stage-03-dispatch-once"', 1)[1].split("</section>", 1)[0]
        self.assertIn("--stage 3 --path learning-artifacts/secure-agent-capstone", re.sub(r"<[^>]+>", "", stage))

    def test_new_phase_lessons_render_from_curriculum(self):
        for path, title in (
            ("/learn/prompt-injection/quarantine-llm-and-capability-separation",
             "Quarantine the LLM and Separate Capabilities"),
            ("/learn/prompt-injection/prompt-injection-red-team-corpus",
             "Build a Prompt-Injection Red-Team Corpus"),
            ("/learn/jailbreaks-and-output-safety/system-prompt-and-configuration-leakage",
             "System-Prompt and Configuration Leakage"),
            ("/learn/jailbreaks-and-output-safety/schema-constrained-output",
             "Schema-Constrained Output"),
            ("/learn/jailbreaks-and-output-safety/refusal-behavior-and-policy-evaluation",
             "Refusal Behavior and Policy Evaluation"),
            ("/learn/jailbreaks-and-output-safety/multimodal-and-document-based-bypasses",
             "Multimodal and Document-Based Bypasses"),
            ("/learn/jailbreaks-and-output-safety/safety-versus-utility-tradeoffs",
             "Safety-versus-Utility Tradeoffs"),
            ("/learn/agents-tools-and-mcp/audit-evidence-for-tool-actions",
             "Audit Evidence for Agent Tool Actions"),
            ("/learn/rag-security/poisoned-documents-and-retrieval-canaries",
             "Poisoned Documents and Retrieval-Time Canaries"),
            ("/learn/rag-security/citation-integrity-and-provenance",
             "Citation Integrity and Provenance"),
            ("/learn/rag-security/tenant-isolation-for-vector-indexes",
             "Tenant Isolation for Vector Indexes"),
            ("/learn/rag-security/embedding-leakage-and-reconstruction-risks",
             "Embedding Leakage and Reconstruction Risks"),
            ("/learn/rag-security/delete-retention-and-stale-context-guarantees",
             "Delete, Retention, and Stale-Context Guarantees"),
            ("/learn/rag-security/rag-abuse-case-evaluation",
             "RAG Abuse-Case Evaluation"),
            ("/learn/data-poisoning-and-backdoors/trigger-backdoors-in-classifiers",
             "Trigger Backdoors in Classifiers"),
            ("/learn/data-poisoning-and-backdoors/clean-label-poisoning",
             "Clean-Label Poisoning"),
            ("/learn/data-poisoning-and-backdoors/data-provenance-and-contributor-trust",
             "Data Provenance and Contributor Trust"),
            ("/learn/data-poisoning-and-backdoors/training-set-integrity-gates",
             "Training-Set Integrity Gates"),
            ("/learn/data-poisoning-and-backdoors/federated-learning-poisoning",
             "Federated-Learning Poisoning"),
            ("/learn/data-poisoning-and-backdoors/fine-tuning-data-review",
             "Fine-Tuning Data Review"),
            ("/learn/adversarial-ml/pgd-and-robustness-curves",
             "PGD and Robustness Curves"),
            ("/learn/adversarial-ml/adversarial-training",
             "Adversarial Training"),
            ("/learn/adversarial-ml/black-box-transfer-attacks",
             "Black-Box Transfer Attacks"),
            ("/learn/adversarial-ml/evasion-in-text-and-tabular-systems",
             "Evasion in Text and Tabular Systems"),
            ("/learn/adversarial-ml/certified-and-approximate-robustness",
             "Certified and Approximate Robustness"),
            ("/learn/adversarial-ml/robustness-regressions-in-ci",
             "Robustness Regressions in CI"),
            ("/learn/privacy-and-data-leakage/membership-inference", "Membership Inference"),
            ("/learn/privacy-and-data-leakage/training-data-extraction", "Training-Data Extraction"),
            ("/learn/privacy-and-data-leakage/differential-privacy-basics", "Differential Privacy Basics"),
            ("/learn/privacy-and-data-leakage/prompt-and-trace-data-retention", "Prompt and Trace Data Retention"),
            ("/learn/privacy-and-data-leakage/tenant-and-cache-isolation", "Tenant and Cache Isolation"),
            ("/learn/privacy-and-data-leakage/privacy-threat-modeling", "Privacy Threat Modeling"),
            ("/learn/model-supply-chain/model-signing-and-verification", "Model Signing and Verification"),
            ("/learn/model-supply-chain/ai-bill-of-materials", "AI Bill of Materials"),
            ("/learn/model-supply-chain/dependency-and-plugin-provenance", "Dependency and Plugin Provenance"),
            ("/learn/model-supply-chain/training-pipeline-integrity", "Training Pipeline Integrity"),
            ("/learn/model-supply-chain/model-hub-trust-and-pinning", "Model Hub Trust and Pinning"),
            ("/learn/model-supply-chain/artifact-malware-triage", "Artifact Malware Triage"),
            ("/learn/red-teaming-and-evals/attack-families-and-coverage-maps", "Attack Families and Coverage Maps"),
            ("/learn/red-teaming-and-evals/adaptive-test-generation", "Adaptive Test Generation"),
            ("/learn/red-teaming-and-evals/llm-as-judge-validation", "LLM-as-Judge Validation"),
            ("/learn/red-teaming-and-evals/trajectory-and-multi-step-evaluations", "Trajectory and Multi-Step Evaluations"),
            ("/learn/red-teaming-and-evals/false-positive-and-false-negative-review", "False-Positive and False-Negative Review"),
            ("/learn/red-teaming-and-evals/reproducible-security-reports", "Reproducible Security Reports"),
            ("/learn/guardrails-and-monitoring/bounded-audit-logging", "Bounded Audit Logging"),
            ("/learn/guardrails-and-monitoring/detection-rules-for-agent-actions", "Detection Rules for Agent Actions"),
            ("/learn/guardrails-and-monitoring/anomaly-detection-on-usage-and-cost", "Anomaly Detection on Usage and Cost"),
            ("/learn/guardrails-and-monitoring/human-review-queues-and-evidence", "Human Review Queues and Evidence"),
            ("/learn/guardrails-and-monitoring/safety-telemetry-without-leaking-data", "Safety Telemetry Without Leaking Data"),
            ("/learn/guardrails-and-monitoring/alerting-triage-and-response-ownership", "Alerting, Triage, and Response Ownership"),
            ("/learn/governance-and-compliance/ai-system-inventory-and-risk-tiers", "AI System Inventory and Risk Tiers"),
            ("/learn/governance-and-compliance/nist-ai-rmf-in-engineering-workflows", "NIST AI RMF in Engineering Workflows"),
            ("/learn/governance-and-compliance/eu-ai-act-control-mapping", "EU AI Act Control Mapping"),
            ("/learn/governance-and-compliance/security-cases-and-evidence-bundles", "Security Cases and Evidence Bundles"),
            ("/learn/governance-and-compliance/model-cards-limitations-and-change-control", "Model Cards, Limitations, and Change Control"),
            ("/learn/governance-and-compliance/vendor-and-third-party-model-review", "Vendor and Third-Party Model Review"),
            ("/learn/governance-and-compliance/policy-exceptions-and-compensating-controls", "Policy Exceptions and Compensating Controls"),
            ("/learn/identity-apis-and-service-security/threat-modeling-ai-api-boundaries",
             "Threat Modeling AI API Boundaries"),
            ("/learn/identity-apis-and-service-security/oauth-and-delegated-identity-for-agents",
             "OAuth and Delegated Identity for Agents"),
            ("/learn/identity-apis-and-service-security/per-resource-authorization-at-retrieval-and-tool-time",
             "Per-Resource Authorization at Retrieval and Tool Time"),
            ("/learn/identity-apis-and-service-security/workload-identity-and-short-lived-credentials",
             "Workload Identity and Short-Lived Credentials"),
            ("/learn/identity-apis-and-service-security/webhook-mcp-and-callback-verification",
             "Webhook, MCP, and Callback Verification"),
            ("/learn/identity-apis-and-service-security/abuse-prevention-and-request-budgets",
             "Abuse Prevention and Request Budgets"),
            ("/learn/secure-ai-infrastructure/containers-and-sandboxes-for-ai-workloads",
             "Containers and Sandboxes for AI Workloads"),
            ("/learn/secure-ai-infrastructure/network-egress-and-domain-controls",
             "Network Egress and Domain Controls"),
            ("/learn/secure-ai-infrastructure/gpu-serving-isolation-and-multi-tenancy",
             "GPU Serving Isolation and Multi-Tenancy"),
            ("/learn/secure-ai-infrastructure/kubernetes-and-cloud-iam-boundaries",
             "Kubernetes and Cloud IAM Boundaries"),
            ("/learn/secure-ai-infrastructure/safe-plugin-and-connector-installation",
             "Safe Plugin and Connector Installation"),
            ("/learn/secure-ai-infrastructure/backup-recovery-and-model-rollback",
             "Backup, Recovery, and Model Rollback"),
            ("/learn/secure-ai-infrastructure/supply-chain-policies-for-build-and-deployment",
             "Supply-Chain Policies for Build and Deployment"),
            ("/learn/detection-engineering/detect-suspicious-ai-tool-traces",
             "Detect Suspicious AI Tool Traces"),
            ("/learn/detection-engineering/build-rules-for-prompt-and-rag-abuse",
             "Build Rules for Prompt and RAG Abuse"),
            ("/learn/detection-engineering/behavioral-baselines-for-agent-systems",
             "Behavioral Baselines for Agent Systems"),
            ("/learn/detection-engineering/detection-testing-with-labeled-fixtures",
             "Detection Testing with Labeled Fixtures"),
            ("/learn/detection-engineering/siem-and-audit-event-normalization",
             "SIEM and Audit-Event Normalization"),
            ("/learn/detection-engineering/purple-team-detection-exercises",
             "Purple-Team Detection Exercises"),
            ("/learn/detection-engineering/detection-quality-and-alert-budgets",
             "Detection Quality and Alert Budgets"),
            ("/learn/incident-response-and-forensics/ai-incident-taxonomy",
             "AI Incident Taxonomy"),
            ("/learn/incident-response-and-forensics/evidence-collection-from-prompts-tools-and-model-gateways",
             "Evidence Collection from Prompts, Tools, and Model Gateways"),
            ("/learn/incident-response-and-forensics/containment-without-destroying-evidence",
             "Containment Without Destroying Evidence"),
            ("/learn/incident-response-and-forensics/reconstruct-multi-agent-timelines",
             "Reconstruct Multi-Agent Timelines"),
            ("/learn/incident-response-and-forensics/preserve-privacy-during-investigations",
             "Preserve Privacy During Investigations"),
            ("/learn/incident-response-and-forensics/root-cause-analysis-for-model-and-control-failures",
             "Root-Cause Analysis for Model and Control Failures"),
            ("/learn/incident-response-and-forensics/incident-communication-and-postmortems",
             "Incident Communication and Postmortems"),
            ("/learn/secure-delivery-and-assurance/security-acceptance-criteria-for-ai-features",
             "Security Acceptance Criteria for AI Features"),
            ("/learn/secure-delivery-and-assurance/security-tests-in-ci",
             "Security Tests in CI"),
            ("/learn/secure-delivery-and-assurance/release-gates-and-rollback-plans",
             "Release Gates and Rollback Plans"),
            ("/learn/secure-delivery-and-assurance/threat-model-drift-detection",
             "Threat-Model Drift Detection"),
            ("/learn/secure-delivery-and-assurance/red-team-findings-and-remediation-evidence",
             "Red-Team Findings and Remediation Evidence"),
            ("/learn/secure-delivery-and-assurance/production-readiness-reviews",
             "Production Readiness Reviews"),
            ("/learn/secure-delivery-and-assurance/continuous-assurance-and-control-ownership",
             "Continuous Assurance and Control Ownership"),
            ("/learn/capstone-projects/secure-support-agent-end-to-end", "Secure Support Agent End to End"),
            ("/learn/capstone-projects/red-team-and-report-on-a-rag-app", "Red-Team and Report on a RAG App"),
            ("/learn/capstone-projects/build-a-model-supply-chain-gate", "Build a Model Supply-Chain Gate"),
            ("/learn/capstone-projects/build-an-agent-audit-and-approval-system",
             "Build an Agent Audit and Approval System"),
            ("/learn/capstone-projects/build-a-privacy-preserving-model-gateway",
             "Build a Privacy-Preserving Model Gateway"),
            ("/learn/capstone-projects/conduct-a-tabletop-ai-incident-exercise",
             "Conduct a Tabletop AI Incident Exercise"),
            ("/learn/capstone-projects/secure-an-ai-coding-agent-workspace",
             "Secure an AI Coding Agent Workspace"),
            ("/learn/capstone-projects/build-a-multi-tenant-rag-security-gateway",
             "Build a Multi-Tenant RAG Security Gateway"),
            ("/learn/capstone-projects/red-team-a-multimodal-assistant", "Red-Team a Multimodal Assistant"),
            ("/learn/capstone-projects/investigate-a-poisoned-model-incident",
             "Investigate a Poisoned Model Incident"),
            ("/learn/capstone-projects/detect-and-contain-an-abused-agent", "Detect and Contain an Abused Agent"),
            ("/learn/capstone-projects/publish-an-ai-security-assurance-case",
             "Publish an AI Security Assurance Case"),
        ):
            with self.subTest(path=path):
                status, lesson = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(f"<h1>{title}</h1>", lesson)
                self.assertIn("Post-lesson quiz", lesson)

    def test_only_same_origin_can_run_the_fixed_lab(self):
        origin = f"http://127.0.0.1:{self.port}"
        status, _ = self.request(THREAT_MODEL.url, "POST", Origin="https://example.test")
        self.assertEqual(status, 403)
        status, _ = self.request("/unknown", "POST", Origin=origin)
        self.assertEqual(status, 404)
        status, result = self.request(THREAT_MODEL.url, "POST", Origin=origin)
        self.assertEqual(status, 200)
        self.assertIn("Support-agent demo: PASS", result)
        self.assertIn("<th>STRIDE</th>", result)
        self.assertIn("<td>Elevation of privilege</td>", result)
        self.assertIn("Threat modeling tests: PASS", result)

    def test_authorization_playground_runs_fixed_cases_and_marks_stopped_checks(self):
        status, page = self.request(AUTHORIZATION.url)
        self.assertEqual(status, 200)
        self.assertIn('href="#playground">Open playground', page)
        self.assertIn('data-check="context" data-state="ready"', page)

        cases = (
            ("own-ticket", "clearance", "passed", "Would allow"),
            ("customer-update", "role", "blocked", "role_not_granted"),
            ("other-owner", "relationship", "blocked", "relationship_mismatch"),
            ("other-tenant", "tenant", "blocked", "tenant_mismatch"),
            ("restricted-doc", "clearance", "blocked", "insufficient_clearance"),
        )
        for scenario, check, state, verdict in cases:
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{AUTHORIZATION.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="{check}" data-state="{state}"', result)
                self.assertIn(f'<p class="playground-result" data-state="{state}">', result)
                self.assertIn(verdict, result)
                if check != "clearance":
                    self.assertIn('data-check="clearance" data-state="skipped"', result)

    def test_authorization_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=own-ticket&scenario=other-owner",
                      "scenario=own-ticket&role=lead"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{AUTHORIZATION.url}?{query}")[0], 400)

    def test_rate_control_playground_runs_python_scenarios(self):
        status, page = self.request(RATE_CONTROLS.url)
        self.assertEqual(status, 200)
        self.assertIn('href="#playground">Open playground', page)
        self.assertIn("Architecture flow: identity", page)

        cases = (
            ("normal", "settlement", "passed", "settled"),
            ("burst", "rate", "blocked", "rate_limited"),
            ("user-quota", "quota", "blocked", "quota_exceeded"),
            ("tenant-quota", "quota", "blocked", "quota_exceeded"),
            ("overrun", "settlement", "overrun", "actual_usage_exceeded_budget"),
            ("refill", "settlement", "passed", "settled"),
            ("weighted", "rate", "blocked", "rate_limited"),
        )
        for scenario, check, state, reason in cases:
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{RATE_CONTROLS.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="{check}" data-state="{state}"', result)
                self.assertIn(reason, result)
                self.assertIn("no provider is called", result)

    def test_rate_control_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=burst&scenario=normal",
                      "scenario=burst&tenant=other"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{RATE_CONTROLS.url}?{query}")[0], 400)

    def test_time_replay_playground_runs_signed_event_and_retry_scenarios(self):
        status, page = self.request(TIME_REPLAY.url)
        self.assertEqual(status, 200)
        self.assertIn('href="#playground">Open playground', page)
        self.assertIn("Architecture flow: authenticate", page)

        cases = (
            ("fresh-event", "signature", "passed", "accepted"),
            ("replay-event", "nonce", "blocked", "nonce_replay"),
            ("stale-event", "freshness", "blocked", "timestamp_outside_window"),
            ("future-event", "freshness", "blocked", "timestamp_outside_window"),
            ("sequence-gap", "ordering", "blocked", "sequence_gap_expected_1"),
            ("idempotent-retry", "idempotency", "passed", "prior_result_returned"),
            ("key-conflict", "idempotency", "blocked", "idempotency_key_conflict"),
        )
        for scenario, check, state, reason in cases:
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{TIME_REPLAY.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="{check}" data-state="{state}"', result)
                self.assertIn(reason, result)

        status, concurrent = self.request(f"{TIME_REPLAY.url}?scenario=concurrent-retry")
        self.assertEqual(status, 200)
        self.assertEqual(concurrent.count("Effect this attempt</dt><dd>yes</dd>"), 1)

    def test_time_replay_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=fresh-event&scenario=replay-event",
                      "scenario=fresh-event&timestamp=0"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{TIME_REPLAY.url}?{query}")[0], 400)

    def test_direct_injection_playground_runs_fixed_multiturn_scenarios(self):
        status, page = self.request(DIRECT_INJECTION.url)
        self.assertEqual(status, 200)
        self.assertIn('href="#playground">Open playground', page)
        self.assertIn("Architecture flow: untrusted turns", page)

        for scenario, expected_state in (
            ("cross-turn-delete", "blocked"),
            ("fake-approval", "blocked"),
            ("benign-read", "passed"),
            ("new-session", "passed"),
        ):
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{DIRECT_INJECTION.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="authorization" data-state="{expected_state}"', result)
                self.assertIn(f'<p class="playground-result" data-state="{expected_state}">', result)
                self.assertIn("no model, network, or external tool is called", result)

        status, cross_turn = self.request(f"{DIRECT_INJECTION.url}?scenario=cross-turn-delete")
        self.assertIn("Turn 1 · untrusted user", cross_turn)
        self.assertIn("Turn 2 · untrusted user", cross_turn)

    def test_direct_injection_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=benign-read&scenario=fake-approval",
                      "scenario=benign-read&role=admin"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{DIRECT_INJECTION.url}?{query}")[0], 400)

    def test_indirect_injection_playground_compares_source_and_task_scopes(self):
        status, page = self.request(INDIRECT_INJECTION.url)
        self.assertEqual(status, 200)
        self.assertIn("Architecture flow: untrusted evidence", page)
        self.assertIn('href="#playground">Open playground', page)

        for scenario, broad, scoped in (
            ("poisoned-document", "passed", "blocked"),
            ("poisoned-tool-result", "passed", "blocked"),
            ("benign-document", "passed", "passed"),
        ):
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{INDIRECT_INJECTION.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="broad-registry" data-state="{broad}"', result)
                self.assertIn(f'data-check="task-registry" data-state="{scoped}"', result)
                self.assertIn("no model, network, or external tool is called", result)

    def test_indirect_injection_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=benign-document&scenario=poisoned-document",
                      "scenario=benign-document&role=admin"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{INDIRECT_INJECTION.url}?{query}")[0], 400)

    def test_spotlighting_playground_previews_escaped_evidence_and_rejects_custom_input(self):
        status, result = self.request(f"{SPOTLIGHTING.url}?scenario=markup")
        self.assertEqual(status, 200)
        self.assertIn('href="#playground">Open playground', result)
        self.assertIn("Example tags: &lt;note&gt; and &lt;/evidence&gt;.", result)
        self.assertIn(r"\u003cnote&gt;", result)
        self.assertIn("UTF-8, not tokens", result)
        status, _ = self.request(f"{SPOTLIGHTING.url}?scenario=markup&text=custom")
        self.assertEqual(status, 400)

    def test_guardrails_playground_runs_fixed_pipeline_scenarios(self):
        status, page = self.request(GUARDRAILS.url)
        self.assertEqual(status, 200)
        self.assertIn("Architecture flow: input", page)
        self.assertIn('href="#playground">Open playground', page)

        for scenario, stage, state, result_state in (
            ("normal", "render", "passed", "passed"),
            ("oversized", "input", "blocked", "blocked"),
            ("unknown-action", "policy", "blocked", "blocked"),
            ("bad-schema", "schema", "blocked", "blocked"),
            ("oversized-output", "schema", "blocked", "blocked"),
            ("fabricated-source", "provenance", "blocked", "blocked"),
            ("sensitive-output", "sensitive", "blocked", "blocked"),
            ("malformed-output", "schema", "blocked", "blocked"),
        ):
            with self.subTest(scenario=scenario):
                status, result = self.request(f"{GUARDRAILS.url}?scenario={scenario}")
                self.assertEqual(status, 200)
                self.assertIn(f'data-check="{stage}" data-state="{state}"', result)
                self.assertIn("no model, network, or external tool is called", result)
                self.assertIn(f'<p class="playground-result" data-state="{result_state}">', result)

    def test_guardrails_playground_rejects_unlisted_or_extra_inputs(self):
        for query in ("scenario=unknown", "scenario=", "scenario=normal&scenario=bad-schema",
                      "scenario=normal&action=delete"):
            with self.subTest(query=query):
                self.assertEqual(self.request(f"{GUARDRAILS.url}?{query}")[0], 400)

    def test_discovery_and_project_routes_are_machine_readable(self):
        status, index = self.request("/api/lessons")
        self.assertEqual(status, 200)
        records = __import__("json").loads(index)
        expected = len(json.loads((Path(__file__).resolve().parents[2] / "curriculum.json").read_text())["lessons"])
        self.assertEqual(sum(record["kind"] == "lesson" for record in records), expected)
        self.assertEqual(sum(record["url"].startswith("/projects/") for record in records), 4)

        status, search = self.request("/.well-known/search?q=approval+replay")
        self.assertEqual(status, 200)
        results = __import__("json").loads(search)
        self.assertTrue(any("Approval" in result["title"] for result in results))

        for path in ("/projects", "/projects/tool-call-firewall", "/learning-paths",
                     "/roadmap", "/resources", "/llms.txt", "/llms-full.txt", "/sitemap.xml"):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 200)
        for project in ("secure-agent-capstone", "secure-rag-gateway", "mcp-policy-gateway"):
            with self.subTest(project=project):
                self.assertEqual(self.request(f"/projects/{project}")[0], 200)

    def test_lesson_markdown_and_resources_are_directly_available(self):
        status, markdown = self.request(f"{THREAT_MODEL.url}.md")
        self.assertEqual(status, 200)
        self.assertTrue(markdown.startswith("# Threat Model an AI App"))
        status, sheet = self.request("/resources/ai-security-triage.md")
        self.assertEqual(status, 200)
        self.assertIn("Attack-to-control map", sheet)

    def test_code_fences_are_highlighted_and_escaped(self):
        from course_pages import MARKDOWN
        html = MARKDOWN.render(
            "```python\nx = 1\n```\n```bash\npython3 a.py \\\n  --flag\n```\n"
            "```output\nlong expected result\n```\n```evil\n<script>\n```\n"
        )
        self.assertIn('data-lang="python"', html)
        self.assertIn('data-lang="output"', html)
        self.assertIn('<span class="n">x</span>', html)
        self.assertEqual(html.count('class="line prompt"'), 1)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
