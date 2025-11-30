/**
 * TypeScript interfaces matching backend Pydantic models
 */

export interface UnitInfo {
  id: number;
  name: string;
  symbol: string;
  is_base_unit: boolean;
}

export interface TestSummary {
  id: number;
  name: string;
  short_name: string | null;
  body_system: string | null;
  is_popular: boolean;
}

export interface TestDetail {
  id: number;
  name: string;
  short_name: string | null;
  description: string | null;
  body_system: string | null;
  notes_general: string | null;
  valid_units: UnitInfo[];
  common_populations: string[];
}

export interface EvaluationRequest {
  test_id: number;
  value: number;
  unit_id: number;
  population?: string;
}

export interface ReferenceRangeInfo {
  min_value: number | null;
  max_value: number | null;
  unit: string;
  population_tag: string;
  source_reference: string | null;
}

export interface InterpretationInfo {
  summary: string;
  detailed_text: string | null;
  severity_flag: string | null;
}

export interface EvaluationResult {
  test_name: string;
  user_value: number;
  user_unit: string;
  reference_range: ReferenceRangeInfo;
  status: 'below' | 'within' | 'above';
  status_severity: 'normal' | 'mild' | 'significant';
  interpretation: InterpretationInfo;
  disclaimer: string;
}

export interface ApiError {
  detail: string;
}
