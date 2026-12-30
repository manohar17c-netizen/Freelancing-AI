const auth = document.querySelector('#auth');
const workspace = document.querySelector('#workspace');
const status = document.querySelector('#status');
const signup = new URLSearchParams(location.search).get('action') === 'signup';
const authSwitch = document.querySelector('#authSwitch');
const authSubmit = document.querySelector('#authSubmit');
document.querySelector('#authTitle').textContent = signup ? 'Create account' : 'Sign in';
authSubmit.textContent = signup ? 'Create account' : 'Sign in';
authSubmit.value = signup ? 'register' : 'login';
authSwitch.textContent = signup ? 'Sign in' : 'Create account';
authSwitch.href = signup ? '?action=signin' : '?action=signup';
auth.elements.password.autocomplete = signup ? 'new-password' : 'current-password';
function showStaffField() {
  document.querySelector('#staffField').hidden = !signup || !['interviewer', 'hiring expert'].includes(auth.elements.role.value);
}
auth.elements.role.addEventListener('change', showStaffField);
showStaffField();
const stages = ['Applied', 'Interview', 'Hired', 'Closed'];
let workspaceRole = '', workspaceJobs = [], sampleProfiles = null, samplePage = 0;
const samplesPerPage = 8;

async function request(action, data) {
  const options = data ? {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  } : {};
  const response = await fetch('/product/api/' + action, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}

function showRecord(record) {
  const form = document.createElement('form');
  form.className = 'card';
  form.innerHTML = '<h3></h3><p></p><label class="field">Hiring stage <select name="stage"></select></label><fieldset><legend>Employee progress</legend><label class="check-line"><input type="checkbox" name="onboarding"> Onboarding complete</label><label class="field">Latest performance check-in <textarea name="checkin" maxlength="600"></textarea></label></fieldset><button class="btn small">Save</button>';
  form.querySelector('h3').textContent = record.role;
  form.querySelector('p').textContent = record.reference;
  const fields = form.elements;
  fields.stage.replaceChildren(...stages.map(stage => new Option(stage, stage)));
  fields.stage.value = record.stage;
  fields.onboarding.checked = Boolean(record.onboarding);
  fields.checkin.value = '';
  fields.checkin.placeholder = 'Add a new check-in';
  if (record.goal) form.querySelector('fieldset').prepend(element('p', '90-day goal: ' + record.goal));
  if (record.skills) form.querySelector('fieldset').prepend(element('p', 'Role skills for training: ' + record.skills));
  if (record.history.length) {
    const history = element('ul', '');
    history.append(...record.history.map(item => element('li', item.feedback)));
    form.append(element('h4', 'Check-in history'), history);
  }
  const employee = form.querySelector('fieldset');
  const updateVisibility = () => { employee.hidden = fields.stage.value !== 'Hired'; };
  updateVisibility();
  fields.stage.addEventListener('change', updateVisibility);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    await run(async () => {
      const result = await request('update', {
        id: record.id, stage: fields.stage.value,
        onboarding: fields.onboarding.checked, checkin: fields.checkin.value
      });
      render(result);
      status.textContent = 'Record saved.';
    });
  });
  return form;
}

function render(result) {
  auth.hidden = true;
  workspace.hidden = false;
  document.querySelector('#records').replaceChildren(...result.records.map(showRecord));
}

function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}

function renderSampleCards() {
  if (!sampleProfiles) return;
  const query = document.querySelector('#sampleSearch').value.trim().toLowerCase();
  const kind = document.querySelector('#sampleKind').value;
  const matches = sampleProfiles.filter(p => (!kind || p.kind === kind) &&
    [p.title, p.level, p.skills, p.summary, p.id].join(' ').toLowerCase().includes(query));
  const pages = Math.max(1, Math.ceil(matches.length / samplesPerPage));
  samplePage = Math.min(samplePage, pages - 1);
  const cards = matches.slice(samplePage * samplesPerPage, (samplePage + 1) * samplesPerPage).map(p => {
    const card = element('article', '');
    card.className = 'card';
    card.append(element('h4', p.title + ' · ' + p.id), element('p', p.kind + ' · ' + p.level),
      element('p', p.summary), element('p', 'Skills: ' + p.skills));
    const source = element('a', 'Occupational reference (O*NET)');
    source.href = p.source_url;
    source.target = '_blank';
    source.rel = 'noopener noreferrer';
    card.append(source);
    if (workspaceRole === 'hiring expert' && p.kind === 'job seeker' && workspaceJobs.length) {
      const form = element('form', '');
      const label = element('label', 'Add fictional applicant to a job');
      label.className = 'field';
      const select = document.createElement('select');
      select.required = true;
      select.append(...workspaceJobs.map(job => new Option(job.title, job.id)));
      label.append(select);
      const button = element('button', 'Add sample applicant');
      button.className = 'btn small';
      form.append(label, button);
      form.addEventListener('submit', event => {
        event.preventDefault();
        run(async () => {
          await request('sample-add', {job: Number(select.value), profile: p.id});
          await loadWorkspace();
          status.textContent = 'Fictional applicant added to the selected job.';
        });
      });
      card.append(form);
    }
    return card;
  });
  document.querySelector('#sampleCards').replaceChildren(...(cards.length ? cards : [element('p', 'No matching profiles.')]));
  document.querySelector('#samplePage').textContent = `${matches.length} profiles · Page ${samplePage + 1} of ${pages}`;
  document.querySelector('#samplePrev').disabled = samplePage === 0;
  document.querySelector('#sampleNext').disabled = samplePage >= pages - 1;
}

document.querySelector('#openSamples').addEventListener('click', () => run(async () => {
  const browser = document.querySelector('#sampleBrowser');
  if (!sampleProfiles) sampleProfiles = (await request('sample-library')).profiles;
  browser.hidden = !browser.hidden;
  document.querySelector('#openSamples').textContent = browser.hidden ? 'Browse sample profiles' : 'Hide sample profiles';
  renderSampleCards();
}));
for (const id of ['sampleSearch', 'sampleKind']) {
  document.querySelector('#' + id).addEventListener(id === 'sampleSearch' ? 'input' : 'change', () => {
    samplePage = 0;
    renderSampleCards();
  });
}
document.querySelector('#samplePrev').addEventListener('click', () => { samplePage--; renderSampleCards(); });
document.querySelector('#sampleNext').addEventListener('click', () => { samplePage++; renderSampleCards(); });
document.querySelector('#loadRound').addEventListener('click', () => run(async () => {
  await request('sample-round', {});
  await loadWorkspace();
  status.textContent = 'Practice round loaded with two jobs and six fictional applications.';
}));

function actionForm(action, buttonLabel, fields = [], fixed = {}) {
  const form = document.createElement('form');
  for (const [name, label, limit, type] of fields) {
    const wrapper = element('label', label);
    wrapper.className = 'field';
    const input = document.createElement(type === 'area' ? 'textarea' : 'input');
    input.name = name;
    input.maxLength = limit;
    input.required = type !== 'optional';
    wrapper.append(input);
    form.append(wrapper);
  }
  const button = element('button', buttonLabel);
  button.className = 'btn small';
  form.append(button);
  form.addEventListener('submit', event => {
    event.preventDefault();
    run(async () => {
      const data = {...fixed, ...Object.fromEntries(new FormData(form))};
      if (action === 'apply') {
        const file = form.elements.resume.files[0];
        if (!file || file.size > 2 * 1024 * 1024) throw new Error('Choose a resume up to 2 MB.');
        const encoded = await new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result.split(',')[1]);
          reader.onerror = reject;
          reader.readAsDataURL(file);
        });
        data.resume = {type: file.name.split('.').pop(), data: encoded};
        data.consent = form.elements.consent.checked;
      }
      if (action === 'review') data.consent = form.elements.consent.checked;
      renderHiring(await request(action, data));
      if (action === 'decide') render(await request('records'));
      status.textContent = 'Update saved.';
    });
  });
  return form;
}

function renderHiring({role, jobs, applications}) {
  workspaceRole = role;
  workspaceJobs = jobs;
  document.querySelector('#loadRound').hidden = role !== 'hiring expert';
  document.querySelector('#roundNote').hidden = role !== 'hiring expert';
  if (sampleProfiles) renderSampleCards();
  auth.hidden = true;
  workspace.hidden = false;
  const expert = role === 'hiring expert';
  const candidate = role === 'job seeker' || role === 'interviewee';
  document.querySelector('#roleHeading').textContent = role.replace(/^./, char => char.toUpperCase()) + ' workspace';
  document.querySelector('#internalRecords').hidden = !expert;
  const section = document.querySelector('#hiring');
  section.replaceChildren();
  if (expert) {
    const publish = actionForm('publish', 'Publish job', [
      ['title', 'Job title', 120], ['description', 'Description', 2000, 'area'],
      ['mission', 'Organisation mission and values', 1000, 'optional'],
      ['goal', 'Manager’s 90-day goal', 500, 'optional'],
      ['skills', 'Required skills and weights (e.g. Python:5, SQL:3)', 500, 'optional']
    ]);
    publish.className = 'card';
    section.append(element('h3', 'Publish a role'), publish);
  }
  if (candidate) {
    section.append(element('h3', 'Open jobs'));
    if (!jobs.length) section.append(element('p', 'No jobs have been published yet.'));
    for (const job of jobs) {
      const card = element('article', '');
      card.className = 'card';
      card.append(element('h4', job.title), element('p', job.description));
      if (job.goal) card.append(element('p', '90-day goal: ' + job.goal));
      if (!applications.some(application => application.job === job.id)) {
        const application = actionForm('apply', 'Submit application', [], {job: job.id});
        const upload = element('label', 'Resume (PDF, DOCX or TXT, up to 2 MB)');
        upload.className = 'field';
        const file = document.createElement('input');
        file.type = 'file'; file.name = 'resume'; file.accept = '.pdf,.docx,.txt'; file.required = true;
        upload.append(file);
        const consent = element('label', ' I own this resume or have permission to submit it for this demo.');
        consent.className = 'check-line';
        const check = document.createElement('input');
        check.type = 'checkbox'; check.name = 'consent'; check.required = true;
        consent.prepend(check);
        application.prepend(upload, consent);
        card.append(application);
      } else {
        card.append(element('p', 'Application submitted'));
      }
      section.append(card);
    }
  }
  section.append(element('h3', role === 'interviewer' ? 'Assigned interviews' : 'Applications'));
  if (!applications.length) section.append(element('p', 'There are no records to review yet.'));
  const ordered = [...applications].sort((a, b) => a.job - b.job ||
    (b.brief?.coverage ?? -1) - (a.brief?.coverage ?? -1));
  if (expert && ordered.length) section.append(element('p', 'Applications grouped by role and ordered by weighted skill mentions for review.'));
  for (const application of ordered) {
    const {id, stage, slot, accepted, feedback} = application;
    const card = element('article', '');
    card.className = 'card';
    const candidateName = application.candidate.startsWith('sample:') ?
      'Fictional ' + application.candidate.slice(7).replace('-', ' ') : application.candidate;
    card.append(element('h4', application.title), element('p', `${candidateName} · ${stage}`),
      element('p', application.statement));
    if (application.brief) {
      const {coverage, matched, gaps, questions, evidence, method} = application.brief;
      const brief = document.createElement('details');
      brief.append(element('summary', 'Executive candidate brief'));
      if (application.mission) brief.append(element('p', application.mission));
      if (application.goal) brief.append(element('p', 'Success goal: ' + application.goal));
      if (coverage !== null) brief.append(element('p', 'Application skill coverage: ' + coverage + '%'));
      brief.append(element('p', 'Skills mentioned: ' + (matched.join(', ') || 'None recorded')),
        element('p', 'Skills to verify: ' + (gaps.join(', ') || 'None identified')));
      const prompts = document.createElement('ol');
      prompts.append(...questions.map(question => element('li', question)));
      brief.append(element('h4', 'Evidence and weights'));
      for (const item of evidence) {
        brief.append(element('p', item.skill + ' · weight ' + item.weight + ' · ' +
          (item.mentioned ? 'Mentioned: ' + item.excerpt : 'Not found in resume')));
      }
      brief.append(element('h4', 'Interview questions'), prompts, element('p', 'Method: ' + method),
        element('p', 'Skill mentions are unverified. The hiring team makes the decision.'));
      const print = element('button', 'Print executive report');
      print.type = 'button'; print.className = 'btn light small';
      print.addEventListener('click', () => printBrief(application, brief));
      brief.append(print);
      if (application.ai_review) {
        const review = application.ai_review;
        brief.append(element('h4', 'AI-assisted evidence review'),
          element('p', 'Weighted evidence coverage: ' + review.coverage + '%'));
        for (const item of review.evidence) brief.append(element('p', item.skill + ': ' + item.quote));
        brief.append(element('p', 'Evidence to verify: ' + (review.gaps.join(', ') || 'None flagged')));
        const questions = document.createElement('ol');
        questions.append(...review.questions.map(question => element('li', question)));
        brief.append(questions, element('p', 'AI suggestions require human verification.'));
      }
      if (application.ai_available) {
        const provider = {anthropic: 'Claude (Anthropic)', gemini: 'Gemini', openai: 'OpenAI'}[application.ai_provider];
        if (application.ai_provider !== 'gemini') {
          const reviewForm = actionForm('review', 'Run AI-assisted review', [], {id});
          const notice = element('label', ' I have permission to send this resume text and role criteria to ' + provider + '.');
          notice.className = 'check-line';
          const consent = document.createElement('input');
          consent.type = 'checkbox'; consent.name = 'consent'; consent.required = true;
          notice.prepend(consent);
          reviewForm.prepend(notice);
          brief.append(reviewForm);
        }
        brief.append(actionForm('questions', 'Generate AI interview questions', [], {id}));
        brief.append(element('p', application.ai_provider === 'gemini' ?
          'Sends only recognized generic role skills to Gemini. Resume text is kept out of this request.' :
          'Sends the role goal and skill names to ' + provider + '.'));
      } else {
        brief.append(element('p', 'Standard questions shown. AI generation requires an API key.'));
      }
      card.append(brief);
    }
    if (slot) card.append(element('p', `${slot} · ${accepted ? 'Confirmed' : 'Awaiting confirmation'}`));
    if (feedback) card.append(element('p', 'Interviewer feedback: ' + feedback));
    if (expert && (stage === 'Applied' || stage === 'Interview')) {
      card.append(actionForm('invite', 'Send workspace invitation', [
        ['interviewer', 'Interviewer username', 64], ['slot', 'Date, time and time zone', 100]
      ], {id}));
      const decisions = element('div', '');
      decisions.className = 'action-row';
      decisions.append(actionForm('decide', 'Mark hired', [], {id, stage: 'Hired'}),
        actionForm('decide', 'Close application', [], {id, stage: 'Closed'}));
      card.append(decisions);
    } else if (candidate && stage === 'Interview' && !accepted) {
      card.append(actionForm('accept', 'Confirm interview', [], {id}));
    } else if (role === 'interviewer' && stage === 'Interview' && accepted) {
      card.append(actionForm('feedback', 'Save evaluation',
        [['feedback', 'Interview evidence and evaluation', 2000, 'area']], {id}));
    }
    section.append(card);
  }
}

function printBrief(application, brief) {
  const sheet = document.querySelector('#printReport');
  sheet.replaceChildren(element('h1', 'Nexcruit Executive Candidate Report'),
    element('h2', application.title + ' · ' + application.candidate));
  const copy = brief.cloneNode(true);
  copy.querySelectorAll('button, form, summary').forEach(node => node.remove());
  sheet.append(...copy.childNodes);
  window.print();
}

async function loadWorkspace() {
  const result = await request('hiring');
  renderHiring(result);
  if (result.role === 'hiring expert') render(await request('records'));
}

async function run(action) {
  status.textContent = '';
  try {
    await action();
  } catch (error) {
    status.textContent = error.message;
  }
}

auth.addEventListener('submit', event => {
  event.preventDefault();
  run(async () => {
    await request(authSubmit.value, Object.fromEntries(new FormData(auth)));
    auth.reset();
    await loadWorkspace();
  });
});

document.querySelector('#create').addEventListener('submit', event => {
  event.preventDefault();
  const form = event.currentTarget;
  run(async () => {
    render(await request('create', Object.fromEntries(new FormData(form))));
    form.reset();
  });
});

document.querySelector('#logout').addEventListener('click', () => run(async () => {
  await request('logout', {});
  workspace.hidden = true;
  auth.hidden = false;
  document.querySelector('#records').replaceChildren();
  sampleProfiles = null;
  samplePage = 0;
  document.querySelector('#sampleBrowser').hidden = true;
  document.querySelector('#openSamples').textContent = 'Browse sample profiles';
  document.querySelector('#sampleCards').replaceChildren();
}));

loadWorkspace().catch(() => {});
