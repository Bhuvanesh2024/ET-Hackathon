import React from 'react';
import ComponentCreator from '@docusaurus/ComponentCreator';

export default [
  {
    path: '/AiSOC/blog',
    component: ComponentCreator('/AiSOC/blog', 'b0b'),
    exact: true
  },
  {
    path: '/AiSOC/docs',
    component: ComponentCreator('/AiSOC/docs', 'f3b'),
    routes: [
      {
        path: '/AiSOC/docs',
        component: ComponentCreator('/AiSOC/docs', '486'),
        routes: [
          {
            path: '/AiSOC/docs',
            component: ComponentCreator('/AiSOC/docs', '940'),
            routes: [
              {
                path: '/AiSOC/docs/api/graphql',
                component: ComponentCreator('/AiSOC/docs/api/graphql', '6db'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/api/rest',
                component: ComponentCreator('/AiSOC/docs/api/rest', '7b6'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/api/websocket',
                component: ComponentCreator('/AiSOC/docs/api/websocket', '3dd'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/architecture',
                component: ComponentCreator('/AiSOC/docs/architecture', '0a8'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/architecture/agents',
                component: ComponentCreator('/AiSOC/docs/architecture/agents', '393'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/architecture/graph-schema',
                component: ComponentCreator('/AiSOC/docs/architecture/graph-schema', '6eb'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/architecture/itsm-as-source-of-truth',
                component: ComponentCreator('/AiSOC/docs/architecture/itsm-as-source-of-truth', '72f'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/architecture/overview',
                component: ComponentCreator('/AiSOC/docs/architecture/overview', 'cbd'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/benchmark',
                component: ComponentCreator('/AiSOC/docs/benchmark', '0d9'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/benchmark-methodology',
                component: ComponentCreator('/AiSOC/docs/benchmark-methodology', '238'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/benchmark-scoreboard',
                component: ComponentCreator('/AiSOC/docs/benchmark-scoreboard', 'a39'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/benchmarks/alert-reduction',
                component: ComponentCreator('/AiSOC/docs/benchmarks/alert-reduction', '1be'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/automation-maturity',
                component: ComponentCreator('/AiSOC/docs/concepts/automation-maturity', '546'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/capabilities',
                component: ComponentCreator('/AiSOC/docs/concepts/capabilities', 'c3b'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/cases',
                component: ComponentCreator('/AiSOC/docs/concepts/cases', '8fd'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/detections',
                component: ComponentCreator('/AiSOC/docs/concepts/detections', '248'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/live-actions',
                component: ComponentCreator('/AiSOC/docs/concepts/live-actions', '45d'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/llmops',
                component: ComponentCreator('/AiSOC/docs/concepts/llmops', '8ef'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/model-router',
                component: ComponentCreator('/AiSOC/docs/concepts/model-router', 'dcf'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/concepts/playbooks',
                component: ComponentCreator('/AiSOC/docs/concepts/playbooks', '652'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/',
                component: ComponentCreator('/AiSOC/docs/connectors/', '662'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/abnormal_security',
                component: ComponentCreator('/AiSOC/docs/connectors/abnormal_security', 'a4c'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/api-coverage',
                component: ComponentCreator('/AiSOC/docs/connectors/api-coverage', 'ba7'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/auditd',
                component: ComponentCreator('/AiSOC/docs/connectors/auditd', '89e'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/aws-cloudtrail',
                component: ComponentCreator('/AiSOC/docs/connectors/aws-cloudtrail', 'cb5'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/aws-guardduty',
                component: ComponentCreator('/AiSOC/docs/connectors/aws-guardduty', '6bc'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/aws-security-hub',
                component: ComponentCreator('/AiSOC/docs/connectors/aws-security-hub', '4aa'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/aws-vpc-flow',
                component: ComponentCreator('/AiSOC/docs/connectors/aws-vpc-flow', '728'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/azure-activity',
                component: ComponentCreator('/AiSOC/docs/connectors/azure-activity', '51c'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/azure-defender',
                component: ComponentCreator('/AiSOC/docs/connectors/azure-defender', '8f1'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/azure-entra',
                component: ComponentCreator('/AiSOC/docs/connectors/azure-entra', '28d'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/box',
                component: ComponentCreator('/AiSOC/docs/connectors/box', 'd18'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/cloudflare',
                component: ComponentCreator('/AiSOC/docs/connectors/cloudflare', '80b'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/cloudflare-zt',
                component: ComponentCreator('/AiSOC/docs/connectors/cloudflare-zt', 'cd2'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/confluence-audit',
                component: ComponentCreator('/AiSOC/docs/connectors/confluence-audit', '015'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/datadog',
                component: ComponentCreator('/AiSOC/docs/connectors/datadog', '603'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/devo',
                component: ComponentCreator('/AiSOC/docs/connectors/devo', 'a93'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/dropbox',
                component: ComponentCreator('/AiSOC/docs/connectors/dropbox', 'ed4'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/endpoint-decision-matrix',
                component: ComponentCreator('/AiSOC/docs/connectors/endpoint-decision-matrix', '574'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/exabeam',
                component: ComponentCreator('/AiSOC/docs/connectors/exabeam', 'e41'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/falco',
                component: ComponentCreator('/AiSOC/docs/connectors/falco', 'b89'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/fleetdm',
                component: ComponentCreator('/AiSOC/docs/connectors/fleetdm', '5b0'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/gcp-cloud-audit',
                component: ComponentCreator('/AiSOC/docs/connectors/gcp-cloud-audit', '9ab'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/gcp-scc',
                component: ComponentCreator('/AiSOC/docs/connectors/gcp-scc', '528'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/github',
                component: ComponentCreator('/AiSOC/docs/connectors/github', 'd0d'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/gitlab',
                component: ComponentCreator('/AiSOC/docs/connectors/gitlab', 'ef2'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/google-workspace',
                component: ComponentCreator('/AiSOC/docs/connectors/google-workspace', '85f'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/hello-connector',
                component: ComponentCreator('/AiSOC/docs/connectors/hello-connector', '6ac'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/kubernetes-audit',
                component: ComponentCreator('/AiSOC/docs/connectors/kubernetes-audit', '6a4'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/lacework',
                component: ComponentCreator('/AiSOC/docs/connectors/lacework', '006'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/llm_usage',
                component: ComponentCreator('/AiSOC/docs/connectors/llm_usage', 'c13'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/m365-audit',
                component: ComponentCreator('/AiSOC/docs/connectors/m365-audit', '62d'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/netskope',
                component: ComponentCreator('/AiSOC/docs/connectors/netskope', '6b4'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/oci',
                component: ComponentCreator('/AiSOC/docs/connectors/oci', '54c'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/opsgenie',
                component: ComponentCreator('/AiSOC/docs/connectors/opsgenie', '95c'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/orca',
                component: ComponentCreator('/AiSOC/docs/connectors/orca', 'c04'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/osctrl',
                component: ComponentCreator('/AiSOC/docs/connectors/osctrl', '1de'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/osquery-extensions',
                component: ComponentCreator('/AiSOC/docs/connectors/osquery-extensions', '45c'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/pagerduty',
                component: ComponentCreator('/AiSOC/docs/connectors/pagerduty', 'ceb'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/prisma-cloud',
                component: ComponentCreator('/AiSOC/docs/connectors/prisma-cloud', '111'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/qradar',
                component: ComponentCreator('/AiSOC/docs/connectors/qradar', 'de9'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/securonix',
                component: ComponentCreator('/AiSOC/docs/connectors/securonix', 'c63'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/snowflake',
                component: ComponentCreator('/AiSOC/docs/connectors/snowflake', 'b43'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/sublime_security',
                component: ComponentCreator('/AiSOC/docs/connectors/sublime_security', '4bc'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/sysdig',
                component: ComponentCreator('/AiSOC/docs/connectors/sysdig', '5b8'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/syslog_cef',
                component: ComponentCreator('/AiSOC/docs/connectors/syslog_cef', '201'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/tailscale',
                component: ComponentCreator('/AiSOC/docs/connectors/tailscale', '856'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/tines',
                component: ComponentCreator('/AiSOC/docs/connectors/tines', '010'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/torq',
                component: ComponentCreator('/AiSOC/docs/connectors/torq', '6e8'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/universal-capture',
                component: ComponentCreator('/AiSOC/docs/connectors/universal-capture', '54c'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/vault',
                component: ComponentCreator('/AiSOC/docs/connectors/vault', '0af'),
                exact: true
              },
              {
                path: '/AiSOC/docs/connectors/wazuh',
                component: ComponentCreator('/AiSOC/docs/connectors/wazuh', '4dd'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/windows_event',
                component: ComponentCreator('/AiSOC/docs/connectors/windows_event', 'd2a'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/wiz',
                component: ComponentCreator('/AiSOC/docs/connectors/wiz', '56f'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/connectors/zeek_suricata',
                component: ComponentCreator('/AiSOC/docs/connectors/zeek_suricata', 'd71'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/console/funnel-kpis',
                component: ComponentCreator('/AiSOC/docs/console/funnel-kpis', 'a84'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/console/investigation-rail',
                component: ComponentCreator('/AiSOC/docs/console/investigation-rail', 'f6e'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/console/queue',
                component: ComponentCreator('/AiSOC/docs/console/queue', '188'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/console/rule-tuning',
                component: ComponentCreator('/AiSOC/docs/console/rule-tuning', '28b'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/contributing/dev-setup',
                component: ComponentCreator('/AiSOC/docs/contributing/dev-setup', 'fee'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/contributing/guidelines',
                component: ComponentCreator('/AiSOC/docs/contributing/guidelines', '50b'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/deployment/azure',
                component: ComponentCreator('/AiSOC/docs/deployment/azure', '5ef'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/deployment/docker',
                component: ComponentCreator('/AiSOC/docs/deployment/docker', '120'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/deployment/env-vars',
                component: ComponentCreator('/AiSOC/docs/deployment/env-vars', '4c8'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/deployment/gcp',
                component: ComponentCreator('/AiSOC/docs/deployment/gcp', '9a1'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/deployment/kubernetes',
                component: ComponentCreator('/AiSOC/docs/deployment/kubernetes', '3d2'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/detections/coverage',
                component: ComponentCreator('/AiSOC/docs/detections/coverage', 'a3b'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/detections/hello-hunt',
                component: ComponentCreator('/AiSOC/docs/detections/hello-hunt', 'ca0'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/features/attack-path-agent',
                component: ComponentCreator('/AiSOC/docs/features/attack-path-agent', '4a1'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/features/connector-health',
                component: ComponentCreator('/AiSOC/docs/features/connector-health', '04f'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/features/data-pipeline',
                component: ComponentCreator('/AiSOC/docs/features/data-pipeline', '5b4'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/glossary',
                component: ComponentCreator('/AiSOC/docs/glossary', '398'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/installation',
                component: ComponentCreator('/AiSOC/docs/installation', '37e'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/integrations/mcp',
                component: ComponentCreator('/AiSOC/docs/integrations/mcp', '1bd'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/integrations/misp-push',
                component: ComponentCreator('/AiSOC/docs/integrations/misp-push', 'c76'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/intro',
                component: ComponentCreator('/AiSOC/docs/intro', 'cae'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/adoption-questions',
                component: ComponentCreator('/AiSOC/docs/operations/adoption-questions', '318'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/air-gapped',
                component: ComponentCreator('/AiSOC/docs/operations/air-gapped', 'dd9'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/airgap',
                component: ComponentCreator('/AiSOC/docs/operations/airgap', '9de'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/case-reports',
                component: ComponentCreator('/AiSOC/docs/operations/case-reports', 'cd6'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/codespaces',
                component: ComponentCreator('/AiSOC/docs/operations/codespaces', 'fb3'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/credentials',
                component: ComponentCreator('/AiSOC/docs/operations/credentials', '5a4'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/faq',
                component: ComponentCreator('/AiSOC/docs/operations/faq', '840'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/managed-instance',
                component: ComponentCreator('/AiSOC/docs/operations/managed-instance', '7c8'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/notifications',
                component: ComponentCreator('/AiSOC/docs/operations/notifications', '2b0'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/secrets',
                component: ComponentCreator('/AiSOC/docs/operations/secrets', '393'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/security',
                component: ComponentCreator('/AiSOC/docs/operations/security', '310'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/theming',
                component: ComponentCreator('/AiSOC/docs/operations/theming', 'fab'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/troubleshooting',
                component: ComponentCreator('/AiSOC/docs/operations/troubleshooting', '2ce'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/operations/upgrades',
                component: ComponentCreator('/AiSOC/docs/operations/upgrades', 'ad7'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/cli',
                component: ComponentCreator('/AiSOC/docs/plugins/cli', 'a24'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/go-sdk',
                component: ComponentCreator('/AiSOC/docs/plugins/go-sdk', '363'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/hello-plugin',
                component: ComponentCreator('/AiSOC/docs/plugins/hello-plugin', '9c6'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/lifecycle',
                component: ComponentCreator('/AiSOC/docs/plugins/lifecycle', '35e'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/overview',
                component: ComponentCreator('/AiSOC/docs/plugins/overview', 'c58'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/publishing',
                component: ComponentCreator('/AiSOC/docs/plugins/publishing', '9c9'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/plugins/python-sdk',
                component: ComponentCreator('/AiSOC/docs/plugins/python-sdk', 'd75'),
                exact: true,
                sidebar: "docsSidebar"
              },
              {
                path: '/AiSOC/docs/quickstart',
                component: ComponentCreator('/AiSOC/docs/quickstart', '89a'),
                exact: true,
                sidebar: "docsSidebar"
              }
            ]
          }
        ]
      }
    ]
  },
  {
    path: '/AiSOC/',
    component: ComponentCreator('/AiSOC/', '0f1'),
    exact: true
  },
  {
    path: '*',
    component: ComponentCreator('*'),
  },
];
