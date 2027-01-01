"""Build data.js for the site: the two fake Smartsheet logs, the dictionary rows and where each one is on a HubSpot screenshot.

    python -I build.py

The dictionary text comes from the HubSpot project (scripts/smartsheet_dictionary.py); sheets.json holds the fake rows
(no real patient). Rectangles are x, y, width, height in pixels on the 1568 x 726 screenshots in img/.
TASKS (below the dictionary rows) are the "How do I..." walkthroughs of the second mode.
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r'E:\CodeX\hubspot-ict-cm\scripts')
import smartsheet_dictionary as d  # noqa: E402

SCREENS = [
    ('new-patient', 'New ICT Patient page', 'Create the patient'),
    ('new-patient-bottom', 'New ICT Patient page: the optional parts and Create ICT Patient', 'Create the patient'),
    ('new-patient-created', 'New ICT Patient page: after Create', 'Create the patient'),
    ('new-patient-email', 'New ICT Patient page: Email Draft and Create Another Patient', 'Create the patient'),
    ('overview-duplicate', 'Overview tab: Possible Duplicate Patient', 'Create the patient'),
    ('left-card', 'Patient page: the left card, About This ICT Patient', 'Open the patient'),
    ('overview-1', 'Patient page: Overview tab, Next Step and the Case box', 'Open the patient'),
    ('overview-casetype', 'Overview tab: the Case Type list', 'Overview'),
    ('overview-2', 'Overview tab: Last Contact, Letters, Where each team stands', 'Open the patient'),
    ('overview-3', 'Overview tab: Medical Follow-up, and the left card', 'Open the patient'),
    ('overview-4', 'Overview tab: Liens and Care, Medical Follow-up', 'Open the patient'),
    ('overview-callback', 'Overview tab: Callback Time and Quick Callback, under Last Contact', 'Overview'),
    ('overview-notclosed', 'Overview tab: Case Type No TPL / No Case, Not closed yet', 'Overview'),
    ('overview-closed', 'Overview tab: a closed case, Undo Confirmation', 'Overview'),
    ('whats-left', 'Engagement Steps: What\'s Left', 'Overview'),
    ('demographics-1', 'Patient Demographics tab: Patient', 'Patient Demographics'),
    ('demographics-2', 'Patient Demographics tab: Contact and Address', 'Patient Demographics'),
    ('demographics-3', 'Patient Demographics tab: Emergency Contacts, Parent / Guardian', 'Patient Demographics'),
    ('ed-notes', 'Hospital EMR tab: ED Visit and its notes (first on the tab)', 'Hospital EMR'),
    ('ed-notes-hpi', 'Hospital EMR tab: ED Visit Notes, HPI Notes', 'Hospital EMR'),
    ('ed-visit', 'Hospital EMR tab: ED Visit, Visit', 'Hospital EMR'),
    ('ed-incident', 'Hospital EMR tab: ED Visit, Same Incident', 'Hospital EMR'),
    ('ed-incident-link', 'Same Incident: Link a Patient', 'Hospital EMR'),
    ('ed-incident-linked', 'Same Incident: linked patients', 'Hospital EMR'),
    ('ed-other-visits', 'Hospital EMR tab: ED Visit, Other ER / Hospital Visits', 'Hospital EMR'),
    ('tracker-1', 'Hospital EMR Tracker: H1, H2, H3 and the Step 2 box', 'Hospital EMR'),
    ('tracker-3', 'Hospital EMR Tracker: the case is closed, Close Hospital Account', 'Hospital EMR'),
    ('tracker-close', 'Hospital EMR Tracker: Close the hospital account?', 'Hospital EMR'),
    ('tracker-deadline', 'Hospital EMR Tracker: Deadline Settings', 'Hospital EMR'),
    ('log-call', 'Log a Call', 'Calls'),
    ('log-call-outcome', 'Log a Call: the Call outcome list', 'Calls'),
    ('insurance-top', 'Insurance and Verification tab: Case Documents, Hospital IDs, Health Insurance', 'Insurance'),
    ('insurance-selfpay', 'Insurance and Verification tab: Health Insurance, Self Pay', 'Insurance'),
    ('insurance-selfpay-list', 'Health Insurance: the Health Insurance Status list', 'Insurance'),
    ('insurance-coverage-type', 'Insurance card: New Insurance, Coverage Type', 'Insurance'),
    ('insurance-form', 'Insurance card: New Insurance', 'Insurance'),
    ('insurance-form-save', 'Insurance card: New Insurance, Save Insurance', 'Insurance'),
    ('insurance-policy', 'Payer Order: the first policy', 'Insurance'),
    ('insurance-second', 'Payer Order: the second policy', 'Insurance'),
    ('insurance-added', 'Insurance tab: Added to Hospital EMR', 'Insurance'),
    ('insurance-moved', 'Payer Order: after Move Up', 'Insurance'),
    ('insurance-verify', 'Insurance card: Verify a policy', 'Insurance'),
    ('insurance-verify-result', 'Verify: the Result list', 'Insurance'),
    ('insurance-verify-failed', 'Verify: a failed result needs a note', 'Insurance'),
    ('insurance-notpl', 'Insurance tab: Step 1: Close the Case', 'Insurance'),
    ('insurance-notpl-form', 'Insurance tab: Close the case as No TPL / No Case?', 'Insurance'),
    ('insurance-notpl-reason', 'Close the case: the Reason list', 'Insurance'),
    ('attorney-top', 'Patient Attorney tab', 'Attorney'),
    ('attorney-status', 'Patient Attorney tab: the Attorney Status list', 'Attorney'),
    ('attorney-form', 'Attorneys card: New Attorney', 'Attorney'),
    ('attorney-referred', 'Attorneys card: a firm under Referred To: Pending Sign-up', 'Attorney'),
    ('attorney-rejected', 'Attorneys card: a firm that rejected the patient', 'Attorney'),
    ('attorney-rejected-edit', 'Attorneys card: Edit a rejected firm, the Rejection list', 'Attorney'),
    ('attorney-current', 'Attorneys card: Current Patient Attorney', 'Attorney'),
    ('attorney-verify', 'Attorneys card: Add New Verification', 'Attorney'),
    ('attorney-verify-method', 'Add New Verification: the Verification Method list', 'Attorney'),
    ('attorney-verify-result', 'Add New Verification: the Result list', 'Attorney'),
    ('lien-top', 'Lien and Collection tab', 'Lien'),
    ('lien-form', 'Lien and Collection tab: New Lien', 'Lien'),
    ('patients-list', 'ICT Patients list', 'Open the patient'),
    ('tabs-more', 'Patient page: the More tabs', 'Open the patient'),
    ('activities-menu', 'Patient page: Add activities', 'Calls'),
]

# Rectangles are [x, y, width, height] in pixels of the 1568 x 726 screenshots (the changed ones retaken 2026-12-29).
CASE_TYPE = ('overview-1', [572, 485, 270, 44], 'Case Type (Overview tab, Case box)')
DATE_OF_INJURY = ('overview-1', [572, 540, 270, 44], 'Date of Injury (Overview tab, Case box)')
ADD_INSURANCE = ('insurance-top', [610, 651, 104, 27], '+ Add Insurance')
STAGE = ('overview-1', [233, 377, 150, 36], 'Stage')
NO_TPL = ('insurance-notpl', [479, 630, 144, 22], 'Request to Close Case: No TPL / No Case (an administrator sees Close Case)')
STATUS = ('attorney-top', [476, 230, 219, 45], 'Attorney Status')
CARE = ('overview-4', [554, 499, 612, 82], 'Liens and Care: the Care Coordination record')
APPOINTMENT = ('overview-3', [581, 368, 575, 250], 'Initial Appointment')
INJURY = ('ed-visit', [571, 346, 590, 72], 'Incident Type, Injured Body Parts, Other Injury Notes')
CLOSE = ('tracker-3', [466, 600, 744, 112], 'Step 2: Close the Hospital Account. The button works once the case is closed')
OUTCOME = ('log-call', [1008, 315, 125, 48], 'Call outcome')
LAST_CONTACT = ('overview-2', [556, 203, 298, 167], 'Last Contact')
CALL_NOTES = ('log-call', [927, 450, 490, 55], 'The notes of the call')
COVER_HEALTH = ('insurance-coverage-type', [573, 516, 570, 32], 'Health Insurance (in the Coverage Type list)')
COVER_MEDPAY = ('insurance-coverage-type', [573, 484, 570, 32], 'MedPay (in the Coverage Type list)')

TARGETS = {
    'Date / Intake DATE': [('left-card', [168, 572, 200, 31], 'ICT Intake Date'), ('ed-visit', [772, 431, 190, 38], 'ICT Intake Date')],
    'LAST NAME (GUARDIAN)': [('new-patient', [712, 152, 170, 53], 'Last Name'), ('demographics-1', [974, 304, 180, 36], 'Last Name'),
                             ('demographics-3', [537, 525, 628, 200], 'Parent / Guardian (for a patient under 18)')],
    'FIRST NAME': [('new-patient', [352, 152, 170, 53], 'First Name'), ('demographics-1', [571, 304, 190, 36], 'First Name')],
    'DOB': [('new-patient', [352, 293, 256, 53], 'Date of Birth'), ('demographics-1', [571, 417, 190, 36], 'Date of Birth')],
    'Language / LANGUAGE': [('new-patient', [352, 363, 97, 53], 'Patient Language'), ('demographics-1', [974, 417, 180, 36], 'Patient Language'),
                            ('demographics-1', [571, 474, 190, 36], 'Interpreter Needed')],
    'PHONE': [('new-patient', [352, 222, 278, 53], 'Phone Number, and + Add Phone for a second number'), ('demographics-2', [546, 198, 290, 86], 'Phone Number, Secondary Phone Number')],
    'Additional Contact Info': [('demographics-3', [537, 326, 628, 180], 'Emergency Contacts'), ('demographics-3', [537, 525, 628, 200], 'Parent / Guardian')],
    'ADDRESS': [('demographics-2', [856, 151, 308, 366], 'Address')],
    'EMAIL': [('demographics-2', [546, 300, 290, 56], 'Email: type or paste it and click out of the box; it says Saved')],
    'MRN': [('new-patient', [352, 433, 170, 53], 'MRN'), ('ed-notes', [546, 620, 150, 38], 'MRN')],
    'Account Number': [('new-patient', [532, 433, 170, 53], 'Hospital Account Number'), ('ed-notes', [702, 620, 150, 38], 'Hospital Account Number')],
    'HPH ER': [('new-patient', [459, 363, 170, 53], 'Hospital Facility'), ('ed-visit', [571, 292, 190, 38], 'Hospital Facility')],
    'Patient Engagement Specialist': [('overview-1', [881, 465, 200, 40], 'Owner')],
    'Date Of Injury (DOI)': [('left-card', [168, 537, 200, 31], 'Date of Injury'), DATE_OF_INJURY, ('ed-visit', [974, 292, 180, 38], 'Date of Injury')],
    '(new) Date of Service (DOS)': [('new-patient', [352, 504, 190, 53], 'Date of Service (DOS)'), ('ed-visit', [772, 292, 190, 38], 'Date of Service (DOS)')],
    'BIBA': [('ed-visit', [571, 432, 190, 38], 'BIBA')],
    'Chief Complaint / CHIEF COMPLAINT': [INJURY],
    'Provider Notes': [('ed-notes-hpi', [569, 325, 575, 220], "HPI Notes: the doctor's notes, in ED Visit Notes")],
    'DETAIL/ADMISSION STATUS': [('ed-notes', [537, 148, 628, 256], 'What the hospital wrote: ED Visit Notes'),
                                ('log-call', [927, 450, 490, 55], 'What the patient told us: the notes of the call'), CASE_TYPE],
    'ED visit charges ($)': [('ed-visit', [974, 432, 180, 38], 'ER Bill Amount')],
    'INTAKE/TIME TO CALL': [('overview-callback', [979, 395, 212, 82], 'Callback Time and Quick Callback, under Last Contact. HubSpot sets the time after every call')],
    'INTAKE TIMESTAMP': [('overview-1', [1257, 377, 243, 108], 'Created: recorded by the system')],
    'LINK TO PATIENT FILES': [('overview-1', [554, 358, 612, 62], 'All Files'), ('insurance-top', [546, 371, 290, 100], 'Police / Crash Report, Case Files'),
                              ('ed-notes', [554, 322, 300, 52], 'A file of an ED Visit note: + Add file under that note'),
                              ('ed-notes', [537, 423, 628, 130], 'X-ray and CT reports: Imaging Reports (X-ray, CT)')],
    'Came Back to ER': [('ed-other-visits', [479, 517, 97, 18], '+ Add Another Visit, in Other ER / Hospital Visits'),
                        ('new-patient', [352, 504, 190, 53], 'A new patient with the new DOS')],
    'Lead Owner': [('overview-1', [881, 465, 200, 40], 'Owner')],
    'Calling Team Agent': [('overview-2', [556, 203, 298, 167], 'Last Contact: who called')],
    'CONTACT DATE': [('overview-2', [556, 203, 298, 167], 'Last Contact: when, and how many attempts'), ('log-call', [927, 373, 172, 56], 'Activity date')],
    'Case Management DETAILS': [CALL_NOTES, ('overview-1', [1217, 93, 306, 415], 'Notes and Calls')],
    'LTM/LVM': [OUTCOME],
    'No Answer/ No contact': [OUTCOME],
    'NO CALL/Pt REFUSED': [STAGE],
    'PI': [CASE_TYPE], 'WC': [CASE_TYPE], 'Maybe TPL': [CASE_TYPE], 'At fault Drivers': [CASE_TYPE],
    'NO TPL/NO CASE': [CASE_TYPE, NO_TPL],
    'Not finalised/Unclear TPL Status': [CASE_TYPE],
    'Referral Case': [STATUS],
    'Lost Case': [STAGE],
    'Private health insurance': [ADD_INSURANCE, COVER_HEALTH],
    'Commercial insurance': [ADD_INSURANCE],
    'Nursing Home': [INJURY],
    'School/Sports injury': [INJURY],
    'Union WC': [CASE_TYPE, ADD_INSURANCE],
    'Federal WC': [CASE_TYPE, ADD_INSURANCE],
    'Insurance / Responsible Payer': [('insurance-form', [555, 247, 611, 458], 'New Insurance: one box per fact'),
                                      ('insurance-policy', [555, 139, 611, 330], 'The saved policy, first in the Payer Order'),
                                      ('insurance-top', [546, 269, 290, 150], 'Police Report Number, Police Department, Police / Crash Report')],
    'Health insurance carrier': [ADD_INSURANCE, COVER_HEALTH],
    'MedPay/ UIM': [ADD_INSURANCE, COVER_MEDPAY],
    'TPL Insurance confirmed': [('insurance-verify', [572, 210, 572, 445], 'Verify'), ('insurance-policy', [632, 190, 62, 22], 'Verified')],
    'Insurance Info Last Update Timestamp': [('insurance-policy', [572, 428, 420, 40], 'Added On, Last Verified On')],
    'Insurance Team Agent': [('insurance-policy', [572, 486, 400, 24], 'Verification line: who verified, and when')],
    'Insurance added to EZDocs': [('insurance-added', [478, 599, 180, 30], 'TPL/WC Insurance Added to Hospital Date')],
    'AgreeD to speak to IN network Atty': [STATUS],
    'Referral Timestamp / ATTY Referral Date': [('attorney-form', [477, 316, 719, 45], 'Referred On'), ('attorney-referred', [838, 514, 338, 24], 'Referred On')],
    "Attorney's Detail": [('attorney-form', [477, 182, 719, 120], 'Law Firm, Attorney Name'), ('attorney-referred', [466, 299, 744, 427], 'Referred To: Pending Sign-up')],
    'Attorney Contact Details': [('attorney-form', [477, 376, 719, 197], 'Phone, Fax, Email, Address')],
    "Agreement sent/ PT's not sent back yet": [('attorney-referred', [490, 377, 72, 17], 'Pending Sign-up')],
    'Signed with Atty; Signing Date with IN-N Atty': [('attorney-referred', [488, 620, 80, 24], 'Patient Signed'), ('attorney-top', [838, 558, 338, 24], 'Signed On')],
    'Attorney Declined Case': [('attorney-referred', [570, 620, 127, 24], 'Firm Rejected the Patient'), ('attorney-rejected', [841, 500, 335, 30], 'Rejected On')],
    'Patient has own Atty': [STATUS],
    'Own Attorney; Own Law-Firm; Own Atty/Law-Firm Detail': [('attorney-form', [466, 70, 744, 628], 'New Attorney')],
    'Signed with OUT-N Atty': [('attorney-verify', [572, 371, 572, 305], 'Add New Verification'), ('attorney-top', [490, 376, 104, 18], 'Representing (Verified)')],
    'Needs Appt': [('overview-3', [581, 232, 190, 40], 'Medical Follow-up')],
    'Appt Scheduled': [APPOINTMENT],
    'Appt Location': [('overview-3', [581, 317, 575, 40], 'Medical Follow-up Destination, Provider Name and Location')],
    'Medical Appt Details': [APPOINTMENT, ('overview-3', [776, 232, 190, 40], 'Medical Follow-up Note')],
    'Medical Follow-up Details': [CARE],
    'Scheduled Extra Appointment; Details Of EA': [CARE],
    'Referred Back To HPH / NM': [('overview-3', [581, 317, 280, 40], 'Medical Follow-up Destination')],
    'Accepted By HPH / NWM': [APPOINTMENT],
    'Added to Nimbly': [('left-card', [168, 678, 230, 32], 'Nimbly Patient Link')],
    'Billing Indicator Added to HPH / EPIC': [('tracker-1', [465, 263, 40, 18], 'H1 BI'), ('tracker-1', [466, 298, 243, 152], 'H1 BI: BI Added Date'),
                                              ('left-card', [168, 642, 200, 31], 'BI Added Date')],
    'Billing Added To EPIC': [('insurance-added', [466, 541, 744, 102], 'Added to Hospital EMR, next to the policies')],
    'Atty info added to Epic': [('tracker-1', [717, 298, 242, 152], 'H2: Patient Attorney Added to Hospital Date shows here once the attorney is verified')],
    'No Discovery - Closed after 30 days': [CLOSE, ('tracker-1', [797, 231, 133, 16], 'The hospital deadline'),
                                            ('tracker-deadline', [478, 455, 355, 32], 'Deadline Settings: Hospital Processing Period (Days), 30 unless you type another number')],
    '(new) Same Incident (MVA 1 of 2, seat in the car)': [('ed-incident', [538, 230, 628, 190], 'Same Incident'),
                                                          ('ed-incident-linked', [546, 208, 400, 175], 'Patient 1 of 3, Position in Vehicle and the linked patients')],
    '(new) Self Pay (no health insurance)': [('insurance-selfpay', [856, 503, 306, 156], 'Health Insurance: Health Insurance Status = Self Pay')],
    'Account Closed': [CLOSE],
    '(new) Liens, hospital bills and payments': [('lien-top', [554, 283, 624, 122], 'Lien and Collection: Liens, Hospital Bills')],
}


# ---- The walkthrough (user, 2026-11-16: "walk through 是从点进那个病人开始"): the ICT Patients list, the patient, the tab,
# the click that opens a form, then the field. A field typed when the patient is created comes last, on the New ICT Patient page.
LIST_STEP = ('patients-list', [276, 289, 142, 26], "Open ICT Patients in the left menu and click the patient's name.")
IN_ROW = ' (On a narrow screen it can be under More.)'
UNDER_MORE = ' (On a wide screen it can be in the row itself.)'
TAB_STEP = {
    'Overview': ('overview-1', [534, 93, 152, 38],
                 'The patient page opens. Click the Overview tab. If another tab is showing and Overview is not in the row, click More, then Overview.'),
    'Hospital EMR': ('tabs-more', [960, 150, 150, 26], 'On the patient page, click More, then Hospital EMR.' + UNDER_MORE),
    'Patient Demographics': ('tabs-more', [960, 183, 150, 26], 'On the patient page, click More, then Patient Demographics.' + UNDER_MORE),
    'Insurance and Verification': ('overview-1', [687, 93, 188, 38], 'On the patient page, click the Insurance and Verification tab.' + IN_ROW),
    'Patient Attorney': ('overview-1', [877, 93, 149, 38], 'On the patient page, click the Patient Attorney tab.' + IN_ROW),
    'Lien and Collection': ('tabs-more', [960, 248, 150, 26], 'On the patient page, click More, then Lien and Collection.' + UNDER_MORE),
    'Log a Call': ('activities-menu', [1305, 281, 190, 26],
                   'On the patient page, click Add activities, then Log a call. (The Call button under the patient name does the same.)'),
}
TAB_OF = {'left': 'Overview', 'overview': 'Overview', 'demographics': 'Patient Demographics', 'ed': 'Hospital EMR', 'tracker': 'Hospital EMR',
          'insurance': 'Insurance and Verification', 'attorney': 'Patient Attorney', 'lien': 'Lien and Collection', 'log': 'Log a Call'}
BEFORE = {
    'insurance-form': ('insurance-top', [610, 651, 104, 27], 'Click + Add Insurance and pick the Coverage Type.'),
    'insurance-verify': ('insurance-policy', [572, 600, 60, 32], 'On the policy, click Verify.'),
    'attorney-form': ('attorney-top', [523, 176, 88, 26], 'Click + Add Attorney.'),
    'attorney-verify': ('attorney-current', [488, 693, 114, 27], 'On the current attorney, click Add New Verification.'),
}


# ---- Part A: "How do I..." tasks, independent of the Smartsheet columns (2026-11-18).
# One step = one screenshot, one rectangle, one short sentence (and an optional line of extra help).
# (screen, [x, y, w, h], sentence, kind[, extra help]); kinds: look, tab, click, pick, type, save, field.
OVERVIEW_TAB = ('overview-1', [534, 93, 152, 38], 'Click the Overview tab.', 'tab',
                'If Overview is not in the row of tabs, click More, then Overview.')
HOSPITAL_TAB = ('tabs-more', [960, 150, 150, 26], 'Click More, then Hospital EMR.', 'tab',
                'If Hospital EMR is already in the row of tabs, just click it.')
INSURANCE_TAB = ('overview-1', [687, 93, 188, 38], 'Click the Insurance and Verification tab.', 'tab',
                 'If it is not in the row of tabs, click More, then Insurance and Verification.')
ATTORNEY_TAB = ('overview-1', [877, 93, 149, 38], 'Click the Patient Attorney tab.', 'tab',
                'If it is not in the row of tabs, click More, then Patient Attorney.')
LIEN_TAB = ('tabs-more', [960, 248, 150, 26], 'Click More, then Lien and Collection.', 'tab',
            'If Lien and Collection is already in the row of tabs, just click it.')

TASKS = [
    {'slug': 'create-patient', 'title': 'Create a patient',
     'about': 'On the New ICT Patient page. One page for the whole intake; only the name and the Date of Service are required.',
     'words': 'new patient create add intake enter lead first name last name phone date of birth dob mrn account number dos email draft copy',
     'steps': [
         ('new-patient', [352, 97, 150, 34], 'Open the New ICT Patient page: the Marketplace icon at the top, then Labor Force Coverage Cards.', 'look',
          'Bookmark the page, so the next time it is one click.'),
         ('new-patient', [352, 152, 530, 53], 'Type the First Name and the Last Name. Both are required.', 'type',
          'A middle initial goes in MI, the box between them, not after the first name.'),
         ('new-patient', [352, 222, 170, 53], 'Type the Phone Number.', 'type'),
         ('new-patient', [532, 246, 97, 28], 'A second number? Click + Add Phone and type it in Secondary Phone Number.', 'click',
          'Phone Number is the mobile, the number we call. A home or work number goes in Secondary Phone Number.'),
         ('new-patient', [352, 293, 256, 53], 'Type the Date of Birth as digits. The slashes are added for you.', 'type',
          'A date that cannot be right turns red at once. To pick the day instead, click Calendar.'),
         ('new-patient', [352, 363, 276, 53], 'Pick the Patient Language and the Hospital Facility.', 'pick'),
         ('new-patient', [352, 433, 350, 53], 'Type the MRN and the Hospital Account Number.', 'type',
          'An account number that another patient already has is refused. A new visit has a new account number.'),
         ('new-patient', [352, 504, 190, 53], 'Click Date of Service and pick the day. It is required.', 'field',
          'A day in the future cannot be picked.'),
         ('new-patient-bottom', [352, 255, 712, 300], 'The two optional parts below can wait. Fill in what the hospital record shows and leave the rest empty.', 'look',
          'Everything here can also be filled in later on its tab.'),
         ('new-patient-bottom', [352, 561, 170, 32], 'More than one emergency contact? Click + Add Emergency Contact. Each click opens one more.', 'click',
          'Up to five. Nothing is saved before Create ICT Patient.'),
         ('new-patient-bottom', [352, 631, 144, 34], 'Click Create ICT Patient.', 'save', 'Pressing Enter does nothing. Only this button creates the patient.'),
         ('new-patient-created', [352, 190, 1042, 70], 'The page now shows what was created. Open this patient takes you to the new record.', 'look'),
         ('new-patient-created', [352, 410, 1042, 316], 'Under it is the Email Draft: a subject and a text with everything you entered.', 'look'),
         ('new-patient-email', [369, 157, 187, 32], 'Click Copy Email and Copy Subject, then paste them into your own email.', 'click',
          'HubSpot sends nothing itself.'),
         ('new-patient-email', [352, 677, 170, 34], 'Click Create Another Patient for the next one. The empty form comes back.', 'click'),
     ]},
    {'slug': 'same-person-again', 'title': 'The same person again: a new visit or a duplicate',
     'about': 'A yellow box warns you when a new patient looks like one that exists. It never blocks you.',
     'words': 'duplicate possible duplicate patient same person second visit two cases not a duplicate delete this duplicate merge account number',
     'steps': [
         ('new-patient-created', [352, 280, 1042, 109], 'Right after Create, a yellow box says Possible Duplicate Patient. It names the other record and the reason.', 'look',
          'The reason can be the same phone, the same MRN at the same hospital, the same account number, or the same name and birth date.'),
         ('new-patient-created', [369, 318, 460, 22], 'Look at the Date of Service of the other record. A different date means a new visit.', 'look',
          'One record is one hospital visit. The same person can have several.'),
         ('overview-duplicate', [554, 371, 612, 167], 'Open the new patient. Its Overview tab has the same box. Click the line to open it.', 'click'),
         ('overview-duplicate', [748, 465, 108, 26], 'A new visit of the same person: keep both and click Not a Duplicate.', 'click',
          'The box then goes away on both records, for everyone.'),
         ('overview-duplicate', [590, 497, 139, 26], 'The same visit entered twice, and nothing was done on the new record: click Delete This Duplicate.', 'click',
          'If both records already have work on them, ask a supervisor to merge them.'),
     ]},
    {'slug': 'find-hidden-tab', 'title': 'Find a tab that is under More',
     'about': 'Hospital EMR, Patient Demographics, Activities and Lien and Collection are not in the row of tabs.',
     'words': 'tab hidden more where is hospital emr demographics activities lien collection insurance attorney',
     'steps': [
         ('overview-1', [534, 93, 578, 38], 'Look at the row of tabs on the patient page: Overview, Insurance and Verification, Patient Attorney.', 'look',
          'The tabs you do not see here are under More.'),
         ('overview-1', [1027, 93, 85, 38], 'Click More, to the right of the tabs.', 'click'),
         ('tabs-more', [960, 150, 150, 26], 'Hospital EMR: the ED Visit and the Hospital EMR Tracker.', 'tab'),
         ('tabs-more', [960, 183, 150, 26], 'Patient Demographics: the patient, contact and address.', 'tab'),
         ('tabs-more', [960, 248, 150, 26], 'Lien and Collection: the liens and the hospital bills.', 'tab',
          'The tab you open moves into the row, so the next time More may list other tabs (for example Overview).'),
     ]},
    {'slug': 'case-type-and-injury-date', 'title': 'Pick the Case Type and Date of Injury',
     'about': 'Both are in the Case box on the Overview tab. They save at once.',
     'words': 'case type pi wc possible tpl unknown date of injury doi overview case box',
     'steps': [
         OVERVIEW_TAB,
         ('overview-1', [556, 443, 298, 158], 'Find the Case box. It has Case Type and Date of Injury.', 'look'),
         ('overview-1', [572, 485, 270, 44], 'Click Case Type.', 'click'),
         ('overview-casetype', [573, 267, 262, 230], 'Pick the Case Type from the list, for example PI, WC, PI and WC or Possible TPL.', 'pick',
          'Pick the final Case Type as soon as you know it. Possible TPL means it is still being checked. Unknown is not proof of no coverage.'),
         ('overview-1', [572, 540, 270, 44], 'Click Date of Injury and pick the day.', 'field'),
         ('insurance-top', [546, 219, 290, 46], 'The Insurance and Verification tab shows the Case Type but you do not change it there. It says: Change it on the Overview tab (Case box).',
          'look'),
     ]},
    {'slug': 'add-insurance', 'title': 'Add an insurance',
     'about': 'A new policy goes to the end of the Payer Order list on the Insurance and Verification tab.',
     'words': 'add insurance policy coverage type insurance company claim number policy number third-party liability workers compensation own auto medpay health',
     'steps': [
         INSURANCE_TAB,
         ('insurance-top', [610, 651, 104, 27], 'Click + Add Insurance.', 'click'),
         ('insurance-coverage-type', [573, 384, 570, 180], 'Pick the Coverage Type.', 'pick',
          "Third-Party Liability (TPL) is the other party's insurer. Workers' Compensation (WC) is for a work injury. Own Auto / Vehicle Insurance is the patient's own auto policy."),
         ('insurance-form', [572, 402, 572, 70], 'In Insurance Company, type part of the name and pick it from the list.', 'type',
          'A name that is not in the list becomes a Company when you save.'),
         ('insurance-form', [572, 496, 352, 56], 'Fill in the Claim Number. Add the Policy Number if you have it.', 'type',
          'Whose Policy, Insurance Holder Name, the adjuster and the Billing Address are optional.'),
         ('insurance-form-save', [572, 542, 126, 34], 'Click Save Insurance.', 'save'),
         ('insurance-second', [572, 385, 272, 24], 'The new policy is in the Payer Order list. It says Not Verified.', 'look',
          'What the patient tells you is not a verification. Call the insurance company, then click Verify on the policy.'),
     ]},
    {'slug': 'verify-insurance', 'title': 'Verify an insurance policy',
     'about': 'After you call the insurance company. Each policy is verified on its own.',
     'words': 'verify verification method result verified attempt to verify failed wrong info phone reference confirmation number',
     'steps': [
         INSURANCE_TAB,
         ('insurance-policy', [572, 600, 60, 32], 'Find the policy in the Payer Order list and click Verify on it.', 'click'),
         ('insurance-verify', [572, 252, 572, 56], 'Pick the Verification Method, for example Phone.', 'pick',
          'Call the insurance company first. What the patient tells you is not a verification.'),
         ('insurance-verify', [572, 321, 572, 126], 'Add the number you called and a Reference / Confirmation Number if you like.', 'type',
          'Only the Verification Method and the Result are required.'),
         ('insurance-verify', [572, 462, 572, 56], 'Leave Result on Verified.', 'pick'),
         ('insurance-verify', [572, 617, 138, 34], 'Click Save Verification. The policy shows Verified.', 'save',
          'Your name and the time are recorded by the system.'),
         ('insurance-verify-result', [573, 470, 570, 128], 'If the insurance company says the claim is not the patient\'s, pick Attempt to Verify Failed (Wrong Info) as the Result.', 'pick'),
         ('insurance-verify-failed', [572, 532, 572, 78], 'Write what was wrong in Notes: What Was Wrong (Required). Then click Save Verification.', 'type',
          'The policy then shows Verification Failed and does not count. Click Edit to correct it, then verify again.'),
     ]},
    {'slug': 'change-payer-order', 'title': 'Change which insurance is billed first',
     'about': 'The Payer Order list on the Insurance and Verification tab is in the order the policies are billed.',
     'words': 'payer order primary secondary move up move down billed first order insurance',
     'steps': [
         INSURANCE_TAB,
         ('insurance-policy', [573, 190, 120, 22], 'In Payer Order the top policy is tagged Primary. The next one is Secondary.', 'look'),
         ('insurance-policy', [701, 600, 106, 32], 'Click Move Down on a policy to move it down.', 'click',
          'Nothing reorders the list by itself. Every move is kept in the history.'),
         ('insurance-added', [576, 491, 68, 22], 'Click Move Up on a policy to move it up.', 'click'),
         ('insurance-moved', [554, 160, 612, 52], 'A green message says what changed, for example Progressive is now Primary.', 'look',
          "With two policies of one type, the higher one is that type's Primary: the case verification looks at it."),
     ]},
    {'slug': 'confirm-no-tpl-no-case', 'title': 'Confirm No TPL / No Case',
     'about': 'When there is no insurance and no case. You send a request and an administrator approves it.',
     'words': 'no tpl no case confirm confirmation request to close approve administrator withdraw undo reason note close case',
     'steps': [
         ('overview-1', [572, 485, 270, 44], 'Overview tab, Case box: click Case Type and pick No TPL / No Case.', 'pick',
          'Picking the Case Type does not close the patient.'),
         ('overview-notclosed', [492, 470, 94, 22], 'In the yellow box Not closed yet, click Request to Close.', 'click',
          "The picture is an administrator's screen, where the button says Close This Patient. The same request is at the bottom of the Insurance and Verification tab."),
         ('insurance-notpl-reason', [682, 608, 478, 104], 'Pick the Reason.', 'pick'),
         ('insurance-notpl-form', [682, 615, 478, 55], 'Write a Note. Your request needs one.', 'type',
          "On the administrator's screen in this picture the Note is optional."),
         ('insurance-notpl-form', [682, 677, 100, 22], 'Click Send Request to Close. Nothing is closed yet.', 'save',
          "On the administrator's screen in this picture the button says Yes, Close the Case. Harvey Yang or Kayla Liu approves or declines. Changed your mind? Click Withdraw Request."),
         ('overview-closed', [480, 405, 99, 23], 'After approval the case is closed. To reverse it, click Undo Confirmation.', 'look',
          'Then click Yes, Undo the Confirmation. Call tasks that the close withdrew do not come back.'),
         ('tracker-3', [466, 600, 744, 112], 'The hospital account stays open. The hospital team closes it next.', 'look'),
     ]},
    {'slug': 'close-hospital-account', 'title': 'Close the hospital account',
     'about': 'Step 2, for the hospital team. It works after the case is closed.',
     'words': 'close hospital account step 2 bi removed date billing indicator release reopen no tpl hospital team board',
     'steps': [
         HOSPITAL_TAB,
         ('tracker-3', [466, 374, 744, 38], 'The red box says the case is closed. Remove our billing indicator in the hospital EMR.', 'look',
          'These patients are in the first column of the Hospital Team Board, Close Hospital Account.'),
         ('tracker-3', [478, 677, 116, 22], 'At the bottom, click Close Hospital Account.', 'click',
          "The button is grey until the call team's request is approved."),
         ('tracker-close', [636, 566, 276, 26], 'Pick the BI Removed Date.', 'field',
          'If the indicator was never on the account, pick the day you checked.'),
         ('tracker-close', [636, 667, 150, 22], 'Add a Note if you want. Click Yes, Close the Hospital Account.', 'save',
          'No approval is needed. Closed by mistake? Click Reopen Hospital Account.'),
     ]},
    {'slug': 'attorney', 'title': 'Set Attorney Status, add the attorney and verify',
     'about': 'All on the Patient Attorney tab.',
     'words': 'attorney status own attorney referred declined wants referral undecided add attorney law firm verify representing add new verification follow-up reminder 24 hours 48 hours notification bell follow-up due',
     'steps': [
         ATTORNEY_TAB,
         ('attorney-top', [476, 230, 219, 45], 'Click Attorney Status.', 'click'),
         ('attorney-status', [476, 276, 218, 140], 'Pick the status: Own Attorney, Referred to Attorney, Declined Attorney, Attorney Not Needed, Wants Referral or Undecided.', 'pick',
          'It saves itself. Attorney Not Needed is for a case that needs no attorney, for example the patient is at fault: type why in Why Is No Attorney Needed?, then it is saved. History at the right shows who changed the status and when. The dates are on each firm, not here.'),
         ('attorney-top', [523, 176, 88, 26], 'Click + Add Attorney.', 'click'),
         ('attorney-form', [477, 121, 719, 44], 'Pick the Role. The patient\'s own lawyer is the Current Patient Attorney.', 'pick',
          'A firm you refer the patient to is Referred To (Pending Sign-up), as in this picture. A patient who already has a current attorney does not get Current Patient Attorney in the list: to change the attorney use Replace Attorney.'),
         ('attorney-form', [477, 182, 719, 120], 'Type the Law Firm (required) and pick it from the list. The Attorney Name is optional.', 'type',
          'A law firm that is not in the list becomes a Company when you save.'),
         ('attorney-form', [477, 376, 401, 45], 'Add the Phone, and the Fax or Email if you have them.', 'type'),
         ('attorney-form', [477, 658, 96, 30], 'Click Save Attorney.', 'save',
          'A firm you referred the patient to (Role: Referred To, Pending Sign-up) then shows Follow-Up Reminder under it, set to In 48 Hours: 48 hours later you get a notification (the bell) to ask the firm whether it reached the patient, the firm shows Follow-Up Due and Next Step on the Overview says so. Change it to In 24 Hours or No Reminder there. It saves itself and is answered when you click Patient Signed or Firm Rejected the Patient. No task is made.'),
         ('attorney-current', [488, 693, 114, 27], 'After you call the law office, click Add New Verification on the attorney.', 'click'),
         ('attorney-verify-method', [573, 470, 570, 142], 'Pick the Verification Method: Phone, Email, Written Confirmation or Other.', 'pick'),
         ('attorney-verify-result', [573, 528, 570, 112], 'Pick the Result: Representing, Not Representing or Attempt to Verify Failed (Wrong Info).', 'pick',
          'A failed attempt needs a note saying what was wrong.'),
         ('attorney-verify', [572, 636, 138, 32], 'Click Save Verification. The attorney shows Representing (Verified).', 'save'),
     ]},
    {'slug': 'attorney-referral', 'title': 'The patient signed, or the firm said no',
     'about': 'On a firm you referred the patient to. Patient Attorney tab.',
     'words': 'attorney referral referred firm patient signed signed date rejected declined rejected date firm said no changed mind took the case after all accepted pick up the case undo rejection',
     'steps': [
         ATTORNEY_TAB,
         ('attorney-referred', [488, 620, 80, 24], 'The patient signed: on the firm, click Patient Signed and pick the day.', 'click',
          'The firm becomes the Current Patient Attorney, and the sign-up counts as its verification.'),
         ('attorney-referred', [570, 620, 127, 24], 'The firm said no: click Firm Rejected the Patient, pick the day and confirm.', 'click',
          'The firm moves to Previous Attorneys, marked Rejected by the Firm. Add the next firm with + Add Attorney, or change Attorney Status.'),
         ('attorney-rejected', [491, 598, 37, 22], 'The firm takes the case after all: on the rejected firm, click Edit.', 'click'),
         ('attorney-rejected-edit', [492, 459, 684, 24], 'Set Rejection to Firm Took the Case After All. Then click Save Attorney.', 'pick',
          'The firm goes back under Referred To: Pending Sign-up. When the patient signs, click Patient Signed.'),
     ]},
    {'slug': 'log-call', 'title': 'Log a call',
     'about': 'Every call is logged with its Call outcome.',
     'words': 'call log a call outcome no answer voicemail connected wrong number follow up task callback',
     'steps': [
         ('activities-menu', [1332, 160, 85, 28], 'On the right side, click Add activities.', 'click'),
         ('activities-menu', [1305, 281, 190, 26], 'Click Log a call.', 'click', 'The Call button under the patient name also logs a call.'),
         ('log-call', [1008, 315, 125, 48], 'Click Call outcome.', 'click',
          'A call saved without a Call outcome is not counted.'),
         ('log-call-outcome', [1010, 382, 160, 222], 'Pick the outcome. No answer if nobody picked up, Left voicemail if you left one, Connected if you spoke with the patient.', 'pick'),
         ('log-call', [927, 450, 490, 55], 'Write a short note about the call.', 'type'),
         ('log-call', [927, 626, 82, 32], 'Click Log call.', 'save',
          'Within a few seconds the Call Team box on the Overview tab shows the call.'),
         ('overview-callback', [979, 395, 212, 82], 'HubSpot then sets the next Callback Time. Patient asked for another day? Set it here.', 'look',
          'Not reached: the next working day. Spoke with the patient and not completed: 2 working days later. A time you set for a later day stays. Weekends and holidays are skipped.'),
     ]},
    {'slug': 'hospital-dates', 'title': 'Enter the hospital dates',
     'about': 'On the Hospital EMR tab: read the ED Visit, then enter the dates in the Hospital EMR Tracker.',
     'words': 'hospital emr ed visit notes triage hpi discharge tracker h1 bi added date h2 tpl wc insurance added to hospital date attorney added billing indicator',
     'steps': [
         HOSPITAL_TAB,
         ('ed-notes', [537, 148, 628, 256], 'The ED Visit is first on the tab, and its ED Visit Notes come first: Triage Notes, HPI Notes, Discharge Notes.', 'look',
          'Click a note tab to read the whole note.'),
         ('ed-notes', [554, 322, 300, 52], 'Each note has its own files. Click + Add file under the note to attach a document, for example the discharge papers.', 'look',
          'Up to 10 files per note. They are also listed in All Files on the Overview.'),
         ('ed-notes', [537, 423, 628, 130], 'X-ray and CT reports have their own box: Imaging Reports (X-ray, CT). Click + Add file.', 'look',
          'Not in Case Files. The tag says how many are there; All Files on the Overview lists them too.'),
         ('ed-notes-hpi', [763, 265, 190, 102], 'HPI Notes are the doctor\'s notes (History of Present Illness). Triage Notes are the nurse\'s notes.', 'look'),
         ('ed-visit', [554, 232, 612, 255], 'Under the notes: Hospital Facility, Date of Service (DOS), Date of Injury, Incident Type, BIBA, ICT Intake Date, ER Bill Amount.', 'look',
          'Click a value to change it. It saves at once.'),
         ('tracker-1', [465, 263, 164, 18], 'The Hospital EMR Tracker has one chip for each step: H1, H2 and H3.', 'look'),
         ('tracker-1', [478, 335, 150, 32], 'H1 BI: enter BI Added Date, the day you added the billing indicator in the hospital EMR.', 'field'),
         INSURANCE_TAB,
         ('insurance-added', [478, 599, 180, 30], 'Box Added to Hospital EMR: click TPL/WC Insurance Added to Hospital Date and pick the day.', 'field',
          'Own Auto has its own date here. A line shows only when a policy of that kind is verified.'),
         HOSPITAL_TAB,
         ('tracker-1', [717, 298, 242, 152], 'Attorney: once verified, enter Patient Attorney Added to Hospital Date here in H2.', 'field',
          'The date is not in this picture because this patient has no verified attorney.'),
         ('tracker-1', [980, 391, 66, 18], 'H3: look at the account once a week, then click Check Off.', 'click'),
     ]},
    {'slug': 'same-incident', 'title': 'Link patients from the same accident',
     'about': 'In the Same Incident box on the Hospital EMR tab. It replaces the typed note "MVA 1 of 2".',
     'words': 'same incident accident mva 1 of 2 related together link patients family passenger driver seat position in vehicle car unlink',
     'steps': [
         HOSPITAL_TAB,
         ('ed-incident', [538, 230, 628, 190], 'Scroll to the bottom of the ED Visit card. The Same Incident box is under Visit.', 'look',
          'Not Linked means no other patient is linked to this one yet.'),
         ('ed-incident', [546, 303, 150, 38], 'Pick Position in Vehicle: where this patient was (Driver, Front Passenger, Rear Passenger, Pedestrian ...).', 'pick',
          'It shows for a Motor Vehicle Accident. It saves by itself.'),
         ('ed-incident', [548, 383, 104, 26], 'Click + Link a Patient.', 'click'),
         ('ed-incident-link', [546, 424, 440, 80], 'Patients with the same Date of Service at the same hospital are offered. Check the date of birth and the MRN.', 'look'),
         ('ed-incident-link', [546, 366, 606, 52], 'Someone else? Type a name or an MRN in Find the other patient.', 'type'),
         ('ed-incident-link', [550, 449, 46, 26], 'Click Link next to the right patient. Then click Done.', 'click',
          'Linking once is enough: the link shows on both records.'),
         ('ed-incident-linked', [546, 208, 400, 175], 'Each record now says which patient it is (Patient 1 of 3) and lists the others with their position and stage.', 'look',
          'Click a name to open that patient. A third patient linked from either record is linked with everyone.'),
         ('ed-incident-linked', [870, 288, 52, 24], 'Linked by mistake? Click Unlink, then Yes, Unlink.', 'click',
          'It takes that patient out of the incident. Nothing else changes on either record.'),
     ]},
    {'slug': 'self-pay', 'title': 'Mark a patient as Self Pay (no health insurance)',
     'about': 'Self Pay is not a policy. It is the Health Insurance Status, in the Health Insurance box on the Insurance and Verification tab.',
     'words': 'self pay selfpay no health insurance uninsured health insurance status has health insurance',
     'steps': [
         INSURANCE_TAB,
         ('insurance-top', [856, 440, 306, 156], 'Find the Health Insurance box, under Hospital IDs.', 'look',
          'Not Known Yet means nobody has said whether the patient has health insurance.'),
         ('insurance-selfpay-list', [866, 574, 280, 136], 'Click Health Insurance Status and pick Self Pay (No Health Insurance).', 'pick',
          'It saves by itself. Do not add an insurance for Self Pay.'),
         ('insurance-selfpay', [856, 503, 306, 156], 'The box now shows the tag Self Pay.', 'look',
          'Has Health Insurance shows by itself once a Health Insurance policy is on the list.'),
     ]},
    {'slug': 'processing-period', 'title': 'Change the hospital processing period',
     'about': 'It is 30 days from the Date of Service for every hospital, unless you type another number.',
     'words': 'processing period deadline days 15 30 45 60 90 hospital processing deadline settings extend more time',
     'steps': [
         HOSPITAL_TAB,
         ('tracker-deadline', [466, 393, 105, 18], 'On the Hospital EMR Tracker, open Deadline Settings.', 'click'),
         ('tracker-deadline', [478, 455, 355, 32], 'Click Hospital Processing Period (Days) and type the number of days. Click out of the box to save.', 'type',
          'A whole number from 1 to 365.'),
         ('tracker-deadline', [478, 416, 160, 30], 'The Hospital Processing Deadline moves with it: the Date of Service plus the days.', 'look',
          'The deadline is a reminder. No task is made for it.'),
     ]},
    {'slug': 'create-lien', 'title': 'Create a lien',
     'about': 'On the Lien and Collection tab, once the insurance is verified.',
     'words': 'lien create send the lien to attach bills lien letter confirm and create lien hospital bill',
     'steps': [
         LIEN_TAB,
         ('lien-top', [570, 335, 95, 26], 'Under Liens, click + Create Lien.', 'click',
          'If there is no hospital bill yet, click + Add Hospital Bill first.'),
         ('lien-form', [588, 423, 538, 56], 'Pick who the lien goes to in Send the Lien To.', 'pick',
          'The insurer is offered only when the policy is verified and has a claim number and a full billing address. Otherwise the form says what is missing.'),
         ('lien-form', [588, 527, 538, 50], 'Tick the bills the lien is for under Attach Bills.', 'pick'),
         ('lien-form', [588, 639, 180, 30], 'Click Confirm and Create Lien. Nothing is sent yet.', 'save'),
         ('lien-top', [554, 283, 624, 122], 'Then upload the Lien Letter on that lien. The lien team sends it.', 'look'),
     ]},
    {'slug': 'next-step-and-whats-left', 'title': 'Read Next Step and What\'s Left',
     'about': 'They tell you what to do now and where to do it.',
     'words': 'next step whats left what to do now progress steps overview team boxes engagement',
     'steps': [
         OVERVIEW_TAB,
         ('overview-1', [554, 247, 612, 90], 'Next Step, the blue box at the top, says what to do now. It starts with where to go.', 'look',
          'For example: "Overview tab, Initial Appointment:". Once the patient is reached it can show an insurance line and an attorney line together, because the two do not wait for each other.'),
         ('overview-2', [556, 556, 609, 142], 'Where each team stands: Call Team, Insurance, Attorney and Hospital EMR, each with its steps and a progress bar.', 'look',
          'A closed case (No TPL / No Case confirmed, or the stage No Case or No Response) shows one box, Engagement: Closed, in place of the first three. The steps come back when the case is opened again.'),
         ('overview-2', [572, 656, 100, 26], 'Click What\'s Left to see every step.', 'click',
          'It is also in Reminders on the right side.'),
         ('whats-left', [817, 107, 714, 100], 'Still Needed lists each open step, with what to do and where.', 'look'),
         ('whats-left', [817, 236, 714, 340], 'Completed lists what is done, with the result.', 'look'),
     ]},
]


def walk(targets):
    page = [t for t in targets if t[0] != 'new-patient']
    steps, tab = [], None
    if page:
        steps.append(LIST_STEP + ('open',))
    for screen, rect, label in page:
        left = rect[0] < 430  # the left card ends before the middle column
        name = TAB_OF[screen.split('-')[0]]
        if not left and name != tab:
            steps.append(TAB_STEP[name] + ('tab',))
            tab = name
        if screen in BEFORE and BEFORE[screen] + ('click',) not in steps:
            steps.append(BEFORE[screen] + ('click',))
        steps.append((screen, rect, f'Here it is: {label}.' + (' It is on the left card, whichever tab is open.' if left else ''), 'field'))
    for screen, rect, label in targets:
        if screen == 'new-patient':
            steps.append((screen, rect, (f'For a new patient you type it first, on the New ICT Patient page: {label}.' if page
                                         else f'On the New ICT Patient page: {label}.'), 'create'))
    return [{'screen': a, 'rect': b, 'text': c, 'kind': k} for a, b, c, k in steps]


# Row colours as staff used them (the sheet's Color Keys column); the first rule that fits.
ROW_RULES = [('red', ['NO CALL/Pt REFUSED', 'NO TPL/NO CASE']), ('blue', ["Agreement sent/ PT's not sent back yet"]),
             ('green', ['AgreeD to speak to IN network Atty', 'Signed with Atty']), ('white', ['Patient has own Atty']),
             ('grey', ['LTM/LVM', 'No Answer/ No contact']), ('yellow', ['Appt Scheduled', 'Apoointment Scheduled']), ('pink', ['Needs Appt', 'NEEDS APPOINTMENT'])]


def row_colors(sheet):
    at = {h: i for i, h in enumerate(sheet['header'])}
    return [next((color for color, heads in ROW_RULES if any(h in at and row[at[h]] is True for h in heads)), 'white') for row in sheet['rows']]


def shift_dates(text, days=160):
    """The first fake patient's 2026 dates moved to the month of the HubSpot screenshots (the birth date stays)."""
    def moved(m, sep, order):
        a, b, y = m.group(1), m.group(2), m.group(3)
        if y not in ('26', '2026'):
            return m.group(0)
        day = datetime.date(2026, int(a), int(b)) + datetime.timedelta(days=days)
        pad = len(a) == 2
        return sep.join([f'{day.month:02d}' if pad else str(day.month), f'{day.day:02d}' if pad else str(day.day), str(day.year)[-len(y):]])
    text = re.sub(r'\b(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})\b', lambda m: moved(m, '/', 0), text)
    return re.sub(r'\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b', lambda m: moved(m, '.', 0), text)


def letters(n):
    out = []
    for i in range(n):
        s, k = '', i
        while True:
            s = chr(65 + k % 26) + s
            k = k // 26 - 1
            if k < 0:
                break
        out.append(s)
    return out


def jpeg_size(path):
    """(width, height) of a JPEG, read from its header (no imaging library needed)."""
    with open(path, 'rb') as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            return int.from_bytes(data[i + 7:i + 9], 'big'), int.from_bytes(data[i + 5:i + 7], 'big')
        i += 2 + int.from_bytes(data[i + 2:i + 4], 'big')
    raise ValueError(path)


TASK_KINDS = {'look', 'tab', 'click', 'pick', 'type', 'save', 'field'}


def build_tasks(sizes):
    slugs = [t['slug'] for t in TASKS]
    assert len(slugs) == len(set(slugs)), 'a task slug is used twice'
    out = []
    for t in TASKS:
        steps = []
        for st in t['steps']:
            screen, rect, text, kind = st[:4]
            assert kind in TASK_KINDS, (t['slug'], kind)
            assert screen in sizes, (t['slug'], screen)
            w, h = sizes[screen]
            x, y, rw, rh = rect
            assert x >= 0 and y >= 0 and rw > 0 and rh > 0 and x + rw <= w and y + rh <= h, (t['slug'], screen, rect, (w, h))
            steps.append({'screen': screen, 'rect': rect, 'text': text, 'kind': kind, 'help': st[4] if len(st) > 4 else ''})
        out.append({'slug': t['slug'], 'title': t['title'], 'about': t['about'], 'words': t['words'], 'steps': steps})
    return out


def main():
    sheets = json.load(open(os.path.join(HERE, 'sheets.json'), encoding='utf-8'))
    sheets['hph']['rows'][0] = [shift_dates(v) if isinstance(v, str) else v for v in sheets['hph']['rows'][0]]
    sheets['hph']['name'], sheets['nm']['name'] = 'Patient Intake (MAIN)', 'NM Patient Log'
    sheets['hph']['hospital'], sheets['nm']['hospital'] = 'Humboldt Park', 'Northwestern'
    for s in sheets.values():
        s['letters'] = letters(len(s['header']))
        s['rowColors'] = row_colors(s)
    columns, names = [], set()
    for group, rows in d.GROUPS:
        for name, hph, nm, was, where, how, kind in rows:
            names.add(name)
            columns.append({'id': len(columns), 'group': group, 'name': name.replace('(new) ', ''), 'isNew': name.startswith('(new)'),
                            'hph': [x.strip() for x in hph.split(',') if x.strip()], 'nm': [x.strip() for x in nm.split(',') if x.strip()],
                            'was': was, 'where': where, 'how': how, 'kind': kind,
                            'steps': walk(TARGETS.get(name, []))})
    assert not set(TARGETS) - names, set(TARGETS) - names
    screens = {s for s, _, _ in SCREENS}
    assert all(t['screen'] in screens for c in columns for t in c['steps'])
    sizes = {}
    for s, _, _ in SCREENS:
        path = os.path.join(HERE, 'img', s + '.jpg')
        assert os.path.exists(path), s
        sizes[s] = jpeg_size(path)
        assert sizes[s] == (1568, 726), (s, sizes[s])  # one size for every screenshot; index.html scales by the 1568 width
    unused = sorted(set(f[:-4] for f in os.listdir(os.path.join(HERE, 'img')) if f.endswith('.jpg')) - set(sizes))
    assert not unused, ('screenshots in img/ that are not listed in SCREENS', unused)
    for c in columns:
        for t in c['steps']:
            w, h = sizes[t['screen']]
            x, y, rw, rh = t['rect']
            assert 0 <= x and 0 <= y and x + rw <= w and y + rh <= h, (c['name'], t['screen'], t['rect'])
    tasks = build_tasks(sizes)
    data = {'sheets': sheets, 'columns': columns, 'tasks': tasks, 'screens': [{'id': s, 'title': t} for s, t, g in SCREENS]}
    with open(os.path.join(HERE, 'data.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('window.DATA = ' + json.dumps(data, ensure_ascii=False, indent=1) + ';\n')
    print(len(columns), 'dictionary rows;', sum(1 for c in columns if c['steps']), 'with a walkthrough;', sum(len(c['steps']) for c in columns), 'steps;',
          len(SCREENS), 'screenshots;', len(tasks), 'tasks,', sum(len(t['steps']) for t in tasks), 'task steps')
    for name in ('MRN', 'Insurance / Responsible Payer', 'LTM/LVM', 'Added to Nimbly', 'Came Back to ER'):
        c = next(c for c in columns if c['name'] == name)
        print(' ', name, '->', ' | '.join(f"{s['kind']}:{s['screen']}" for s in c['steps']))
    print('row colours:', sheets['hph']['rowColors'], sheets['nm']['rowColors'])
    print('first fake patient:', [v for v in sheets['hph']['rows'][0][:20] if v != ''][:9])


if __name__ == '__main__':
    main()
