from dataclasses import dataclass
from typing import List

from dataclasses_json import dataclass_json


@dataclass_json
@dataclass
class Address:
    street: str
    address_2: str
    city: str
    zip: str
    state: str
    country: str


@dataclass_json
@dataclass
class FNOL:
    fnol_id: str
    date_of_loss: str
    time_of_loss: str
    Damage_level: str
    Peril: str
    home_habitable: bool
    have_a_contractor: bool
    loss_description: str
    Damage_description: str
    wind_hail_deductible: str
    Datetime_opened: str
    mitigation_needed: bool


@dataclass_json
@dataclass
class ClaimCaseDetails:
    case_id: str
    case_origin: str
    description: str
    status: str
    subject: str
    contact_name: str
    priority: str
    web_email: str
    CATCode: str


@dataclass_json
@dataclass
class LiabilityClaimDetails:
    claim_id: str
    claim_summary_of_loss: str
    claimant_name: str
    claimant_phone: str
    attorney_name: str
    attorney_phone: str
    attorney_email: str


@dataclass_json
@dataclass
class TextPostUpdates:
    update_id: str
    owner: str
    date: str
    text: str


@dataclass_json
@dataclass
class Claim:
    case_number: str
    claim_number:  str
    date_of_loss: str
    claim_URL: str
    claim_id: str
    claim_adjuster: str
    claim_adjuster_supervisor: str
    adjuster_manager: str
    second_adjuster: str
    second_adjuster_supervisor: str
    second_adjuster_type: str
    claims_concierge: str
    claim_vendor: str
    producer: str
    producer_email: str
    producer_email: str
    producer_phone: str
    organization: str
    claim_vendor_exist: bool
    policy_notes_URL: str
    ignore_dupe: bool
    claim_agreement: str
    claims_statement: str
    FNOL: FNOL

    claim_case_details: ClaimCaseDetails
    claim_liability_details: LiabilityClaimDetails

    email_updates: List[TextPostUpdates]
    text_posts_updates: List[TextPostUpdates]
    status_changes: List[TextPostUpdates]


@dataclass_json
@dataclass
class Case:
    case_id: str
    case_owner_alias: str
    subject: str
    case_record_type: str
    date_opened: str
    status: str
    owner: str
    claim: Claim


@dataclass_json
@dataclass
class Person:
    first_name: str
    last_name: str
    dob: str


@dataclass_json
@dataclass
class InsurancePolicy:
    policy_id: str
    policy_type: str
    total: str
    effective_date: str
    expiration_date: str
    loan_number: str
    address: Address
    last_payment_result: str
    policy_bound_date: str
    SFDC_claim: str
    is_duplicate: bool
    unique_checker: str
    #account_name from account
    #client_email_address from account
    client_contact_phone: str
    pending_charges_amount: float
    cancellation_reason: str
    name_insured: Person
    second_insured: Person
    status: str
    underwriting_status: str
    overdue_policy_flag: bool
    # insurance_policy_history: []
    variable_risk_score = 0
    gross_written_premium: str
    link: str
    # insurance_policy_history: []


@dataclass_json
@dataclass
class Account:
    account_name: str
    status: str
    birthday: str
    age: float
    number_of_policies: int
    SF18_ID: str
    customer_service_id: str
    customer_BU: str
    risk_recommendation: bool
    account_record_type: str
    marketing_segment: str
    phone: str
    email: str
    account_owner: str
    echoedge_customer_id: str
    billing_address: Address
    cases: List[Case]
    policies: List[InsurancePolicy]
    # leads_and_referrals: []
    # claims: []
    # opportunities: []
    # person_life_events: []
    # notes_and_attachments: []
    # Account Account relations
    # related contants: []
    # client financial holdings: []
