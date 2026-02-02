/** Organization list item from API. */
export type OrganizationListItem = {
  id: string;
  name: string | null;
  domain: string | null;
  city: string | null;
  state: string | null;
  status: string | null;
  org_type: string | null;
  alignment_decision: string | null;
  priority_score: number | null;
  created_at: string;
  updated_at: string;
};

export type OrganizationDetail = OrganizationListItem & {
  address: string | null;
  phone: string | null;
  email: string | null;
  category: string | null;
  website_intelligence: Record<string, unknown> | null;
  alignment_evidence: string | null;
  alignment_score: number | null;
  personalization_angle: string | null;
  evidence_snippet: string | null;
  size_estimation: string | null;
  event_retreat_signals: Record<string, unknown> | null;
  suppression_reason: string | null;
  discovery_source: string | null;
  outcome_status: string | null;
};

export type OrganizationList = {
  items: OrganizationListItem[];
  total: number;
  page: number;
  page_size: number;
};
