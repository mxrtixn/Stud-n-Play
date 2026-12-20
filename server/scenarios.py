"""Original scenario content. Add new rooms here without changing the frontend."""
ROOMS = [
    dict(id='coffee-order', title='The Coffee Shop', category='Daily life', difficulty='A1', minutes=5, icon='☕', color='amber', npc='Maya · Barista', setting='A busy coffee shop near campus', description='Order your drink, customize it, and pay politely.', intro='Hi there! Welcome to Cedar Coffee. What can I get started for you?', vocabulary=['coffee','tea','menu','small','large','milk','sugar','price','please','receipt'], objectives=[
        {'label':'Order a drink','hint':'Try: “Could I have a coffee, please?”','signals':['coffee','tea','latte','cappuccino','espresso','drink','order','have a']},
        {'label':'Ask for a customization or size','hint':'Ask for a size, different milk, or less sugar.','signals':['small','large','medium','milk','sugar','ice','hot','size','without','extra']},
        {'label':'Ask about the price or payment','hint':'Try asking “How much is it?”','signals':['price','much','cost','pay','card','cash','total','receipt']},
    ]),
    dict(id='lost-luggage', title='Lost at the Airport', category='Travel', difficulty='B1', minutes=8, icon='✈️', color='blue', npc='Alex · Airport Agent', setting='Baggage service desk at an international airport', description='Your suitcase never appeared. Report it and find out what happens next.', intro='Good afternoon. You look concerned. Is there something I can help you with?', vocabulary=['luggage','suitcase','flight','ticket','missing','baggage','claim','description','delivery','reference'], objectives=[
        {'label':'Explain what happened to your luggage','hint':'Tell the agent your suitcase is missing after your flight.','signals':['luggage','suitcase','bag','missing','lost','arrived','flight']},
        {'label':'Describe the missing suitcase','hint':'Describe its color, shape, or size.','signals':['black','blue','red','green','grey','gray','brown','large','small','medium','color','colour','wheel','handle','hard','soft']},
        {'label':'Request the next steps or a reference number','hint':'Ask how to track your luggage or get a claim reference.','signals':['track','reference','number','next','deliver','contact','find','claim','when','how']},
    ]),
    dict(id='job-interview', title='The Job Interview', category='Career', difficulty='B2', minutes=10, icon='💼', color='purple', npc='Jordan · Hiring Manager', setting='A modern tech company meeting room', description='Convince a recruiter you are a good fit for an internship.', intro='Welcome! Thanks for coming in. Could you tell me a little about yourself?', vocabulary=['experience','skills','project','teamwork','internship','strength','challenge','responsibility','opportunity','deadline'], objectives=[
        {'label':'Introduce yourself and your background','hint':'Mention your studies or professional interests.','signals':['student','study','studying','university','degree','major','computer','engineering','name','background']},
        {'label':'Explain one skill or project','hint':'Give a concrete example from a class or previous project.','signals':['project','built','developed','program','python','javascript','skill','team','experience','created','designed','worked']},
        {'label':'Ask the interviewer a thoughtful question','hint':'Ask about the team, the role, or what success looks like.','signals':['team','role','expect','responsibilit','company','opportunit','learn','work','question','internship','what would']},
    ]),
    dict(id='new-roommate', title='The Roommate Problem', category='Social', difficulty='B2', minutes=9, icon='🏠', color='rose', npc='Sam · Roommate', setting='Your shared student apartment', description='Resolve a late-night noise problem without starting a fight.', intro='Hey! You wanted to talk about something? Is everything okay?', vocabulary=['noise','quiet','sleep','respect','schedule','compromise','apartment','neighbor','headphones','agreement'], objectives=[
        {'label':'Explain the problem calmly','hint':'Describe the noise and its effect on your sleep.','signals':['noise','loud','music','sleep','night','quiet','study','wake','volume']},
        {'label':'Suggest a practical compromise','hint':'Propose headphones, quiet hours, or a schedule.','signals':['headphone','after','before','time','hours','lower','quiet','volume','schedule','agree','compromise']},
        {'label':'Reach a respectful agreement','hint':'Ask whether the proposed arrangement works for both of you.','signals':['agree','okay','work','both','thank','deal','fine','understand','appreciate']},
    ]),
    dict(id='first-day-campus', title='First Day on Campus', category='Campus', difficulty='A2', minutes=6, icon='🎓', color='emerald', npc='Taylor · Student Ambassador', setting='University entrance hall', description='Find your classroom and introduce yourself to another student.', intro='Hey! Are you new here? Welcome to campus. Need a hand?', vocabulary=['classroom','building','schedule','lecture','course','major','campus','library','student','direction'], objectives=[
        {'label':'Explain which class or building you need','hint':'Say you are looking for a classroom or lecture.','signals':['class','room','lecture','building','schedule','course','look','find']},
        {'label':'Ask for clear directions','hint':'Ask where to go or how to get there.','signals':['where','how','direction','way','left','right','floor','which']},
        {'label':'Introduce yourself or your major','hint':'Mention what you study or what year you are in.','signals':['study','major','student','year','engineering','computer','business','name','university']},
    ]),
    dict(id='doctor-visit', title='Doctor Appointment', category='Health', difficulty='B1', minutes=8, icon='🩺', color='mint', npc='Dr. Lee · Physician', setting='A neighborhood medical clinic', description='Describe symptoms clearly and ask about your next steps.', intro='Good morning. What brings you in today?', vocabulary=['appointment','symptoms','headache','fever','pain','medicine','duration','allergy','treatment','rest'], objectives=[
        {'label':'Describe your symptoms','hint':'Explain what hurts or how you feel.','signals':['pain','headache','fever','cough','sick','tired','dizzy','hurt','symptom','throat','stomach']},
        {'label':'Explain how long it has been happening','hint':'Say when it started or for how many days.','signals':['day','week','yesterday','today','since','for ','started','morning','night','hour']},
        {'label':'Ask about recommended care','hint':'Ask what you should do next or how to recover.','signals':['should','recommend','treatment','medicine','recover','rest','what can','advice','how long']},
    ]),
    dict(id='restaurant-reservation', title='Dinner Reservation', category='Daily life', difficulty='A2', minutes=6, icon='🍽️', color='orange', npc='Nora · Restaurant Host', setting='A popular restaurant on Friday evening', description='Book a table, clarify timing, and explain your preferences.', intro='Good evening! Thank you for calling Olive Garden Bistro. How may I help you?', vocabulary=['reservation','table','available','tonight','people','time','window','menu','vegetarian','confirm'], objectives=[
        {'label':'Request a table','hint':'Ask for a reservation for dinner.','signals':['book','reservation','reserve','table','dinner']},
        {'label':'Give party size and timing','hint':'Mention the number of people and a time.','signals':['two','three','four','five','six','people','persons','pm','am','o’clock','tonight','tomorrow','7','8','6','9']},
        {'label':'Confirm or ask about availability','hint':'Ask if the table is available or confirm the details.','signals':['confirm','available','okay','great','thank','possible','sure','yes']},
    ]),
    dict(id='shopping-return', title='Return a Purchase', category='Daily life', difficulty='B1', minutes=7, icon='🛍️', color='pink', npc='Jamie · Shop Assistant', setting='Customer service desk at a clothing store', description='Explain why a product is unsuitable and request a fair solution.', intro='Hello! Welcome back. How can I help you today?', vocabulary=['receipt','refund','exchange','size','fit','purchase','policy','damaged','replace','payment'], objectives=[
        {'label':'Explain what went wrong','hint':'Say whether the size, fit or condition is wrong.','signals':['size','small','large','fit','damaged','wrong','broken','problem','purchase','shoes','shirt']},
        {'label':'Ask for a refund or exchange','hint':'Request a refund, replacement or another size.','signals':['refund','exchange','return','replace','money','different','new size']},
        {'label':'Clarify the store policy or receipt','hint':'Ask what documentation or conditions are required.','signals':['receipt','policy','need','require','how','can i','possible','card','days']},
    ]),
    dict(id='flat-hunt', title='Apartment Viewing', category='Housing', difficulty='B2', minutes=10, icon='🏙️', color='cyan', npc='Morgan · Rental Agent', setting='A studio apartment near a university', description='Ask the right questions before renting an apartment.', intro='Nice to meet you. Here is the studio. What would you like to know?', vocabulary=['rent','deposit','utilities','furnished','lease','contract','neighborhood','transport','internet','inspection'], objectives=[
        {'label':'Ask about rent and extra costs','hint':'Ask about monthly rent, deposit or bills.','signals':['rent','price','cost','month','deposit','utilities','bill','expense']},
        {'label':'Ask about the apartment or neighborhood','hint':'Check transport, furnishings or internet.','signals':['furnished','transport','internet','area','neighborhood','station','bus','room','kitchen','wifi']},
        {'label':'Ask about lease terms or next steps','hint':'Ask about the contract, move-in date or application.','signals':['contract','lease','move','apply','application','sign','when','next','document']},
    ]),
    dict(id='team-meeting', title='Your First Team Meeting', category='Career', difficulty='C1', minutes=11, icon='📊', color='indigo', npc='Robin · Project Lead', setting='A sprint planning meeting at a software company', description='Present progress, surface a blocker, and negotiate priorities.', intro='Before we start planning, could you give us an update on your work?', vocabulary=['milestone','scope','deadline','blocker','estimate','deliverable','priority','stakeholder','trade-off','alignment'], objectives=[
        {'label':'Present progress on a task','hint':'Summarize work completed or the status of a project.','signals':['finished','complete','progress','implemented','tested','built','done','working','delivered']},
        {'label':'Explain a risk or blocker','hint':'Mention a dependency, constraint or delay.','signals':['risk','block','issue','problem','delay','dependency','challenge','deadline','concern']},
        {'label':'Propose a next step or priority','hint':'Suggest a realistic action or trade-off.','signals':['priorit','propose','suggest','next','plan','schedule','should','could','focus','deadline']},
    ]),
    dict(id='train-delay', title='Missed Train Connection', category='Travel', difficulty='B1', minutes=8, icon='🚆', color='sky', npc='Casey · Station Agent', setting='Information desk at a crowded train station', description='Find an alternative connection after a train delay.', intro='Hello there. What seems to be the problem with your journey?', vocabulary=['delay','platform','ticket','connection','departure','arrival','replacement','refund','schedule','transfer'], objectives=[
        {'label':'Explain the missed connection','hint':'Describe the delay and your intended destination.','signals':['delay','miss','train','connection','late','station','destination']},
        {'label':'Ask about alternative transport','hint':'Ask about another train or bus.','signals':['other','alternative','next','bus','train','route','how','when','way']},
        {'label':'Clarify your ticket or refund','hint':'Ask whether your current ticket works or if you can get a refund.','signals':['ticket','refund','pay','valid','change','free','price','cost']},
    ]),
    dict(id='networking-event', title='Meet a New Connection', category='Social', difficulty='B2', minutes=9, icon='🤝', color='violet', npc='Avery · Startup Founder', setting='A professional networking meetup', description='Break the ice, explain your interests, and exchange contact details.', intro='Hi! I don’t think we’ve met. What brought you to this event?', vocabulary=['network','industry','background','interest','startup','collaborate','connection','contact','opportunity','experience'], objectives=[
        {'label':'Introduce yourself and what you do','hint':'Mention your studies, role or interests.','signals':['student','study','work','engineering','developer','name','interested','major']},
        {'label':'Ask about the other person’s work','hint':'Show interest in their background or company.','signals':['you','company','work','startup','what','how','industry','project']},
        {'label':'Suggest staying in touch','hint':'Ask to exchange a professional contact.','signals':['contact','linkedin','email','connect','touch','meet','message','follow','number']},
    ]),
]
BY_ID = {room['id']: room for room in ROOMS}

from v4_content import NEW_ROOMS
for rid,title,category,level,icon,color,npc,setting,description,intro,vocab,goals,mode in NEW_ROOMS:
    ROOMS.append(dict(id=rid,title=title,category=category,difficulty=level,minutes=6,icon=icon,color=color,npc=npc,setting=setting,description=description,intro=intro,vocabulary=vocab,objectives=[dict(label=l,hint=h,signals=s) for l,h,s in goals]))
BY_ID = {room['id']: room for room in ROOMS}
