"""Curated expansion. All situations have a fixed learning mode."""
NEW_ROOMS = [
 ('bus-ticket','A Bus Ticket, Please','Travel','A1','🚌','sky','Ticket clerk','A bus station','Buy a ticket, ask when the bus leaves, and check the platform.', 'Good morning! Where are you travelling today?', ['ticket','single','return','departure','platform'], [('Request a ticket','Ask for a ticket to town.',['ticket','town']),('Ask for the departure time','Ask when the bus leaves.',['when','leave','departure']),('Find the platform','Ask which platform to use.',['platform','where'])], 'vocabulary'),
 ('library-card','Join the Library','University','A2','📚','mint','Librarian','A campus library','Register for a library card and borrow a book.', 'Welcome! How can I help?', ['library','card','borrow','return','deadline'], [('Request a card','Ask for a library card.',['card','library']),('Ask about borrowing','Ask how many books you can borrow.',['borrow','books']),('Ask when to return books','Ask when books are due.',['return','due'])], 'vocabulary'),
 ('professor-help','Office Hours','University','B1','🎓','violet','Professor Ellis','A professor’s office','Explain a difficult topic, request help and agree on a study plan.', 'Come in! What would you like to discuss?', ['assignment','concept','deadline','example','practice'], [('Explain your difficulty','Explain what part of the assignment is difficult.',['assignment','understand','difficult','concept']),('Request specific help','Ask for an example or explanation.',['example','explain','show','help']),('Agree on a next step','Propose a way to practice or follow up.',['practice','review','try','meet','next'])], 'adventure'),
 ('tech-support','Fix the Wi-Fi','Technology','B2','💻','cyan','Support technician','Campus IT helpdesk','Explain a connection problem, describe what you tried and ask for a resolution.', 'Hi, what seems to be the problem with your device?', ['connection','network','restart','password','troubleshoot'], [('Describe the problem','Explain how your connection is failing.',['connection','wifi','network','connect']),('Describe what you tried','Tell the technician what steps you already attempted.',['restart','tried','checked','password','reset']),('Request a resolution','Ask what to do next or when it can be fixed.',['fix','help','next','resolve','when'])], 'adventure'),
 ('hotel-desk','Check In at a Hotel','Travel','A2','🏨','orange','Receptionist','A hotel reception desk','Speak to the receptionist to confirm a booking and ask for information.', 'Good evening! Do you have a reservation?', ['booking','reservation','passport','breakfast','checkout'], [('Confirm your reservation','Say you have a booking and give a name.',['booking','reservation','name']),('Ask about breakfast','Ask when or where breakfast is served.',['breakfast','when','time']),('Ask about checkout','Ask what time to check out.',['checkout','check out','leave'])], 'voice'),
 ('phone-appointment','Make an Appointment','Daily life','B1','📞','pink','Receptionist','A telephone call','Arrange a suitable appointment and confirm the details.', 'Hello, how can I help you today?', ['appointment','available','morning','reschedule','confirm'], [('Request an appointment','Say you would like to make an appointment.',['appointment','book','schedule']),('Suggest a time','Suggest a day or time that suits you.',['morning','afternoon','monday','tuesday','day','time']),('Confirm the arrangement','Repeat or confirm the agreed time.',['confirm','see','okay','thank','time'])], 'voice'),
]
EXTRA_PUZZLES = {
 'bus-ticket': [('Request a ticket','Could I have a ticket to town, please?',['does','are','yesterday'],'Could I have is a polite request.','Begin with Could I'),('Ask for departure time','When does the next bus leave?',['is','has','went'],'Use does with the base form leave.','Begin with When does'),('Find the platform','Which platform does the bus leave from?',['are','did','at'],'Which asks for a particular option.','Begin with Which platform')],
 'library-card': [('Request a card','I would like a library card, please.',['does','are','an'],'Would like expresses a polite wish.','Begin with I would'),('Ask about borrowing','How many books can I borrow?',['much','does','is'],'How many is used with countable plural nouns.','Begin with How many'),('Ask when to return books','When do I need to return these books?',['does','is','much'],'When do I need to asks about an obligation.','Begin with When do')],
}
# Controlled substitutions preserve grammar and produce new contexts without AI calls.
VARIATIONS = {
 'coffee-order': [{ 'medium':'large', 'coffee':'tea'}, {'oat':'soy'}, {'coffee':'tea'}],
 'first-day-campus': [{'engineering':'science'}, {'twelve':'ten'}, {'computer science':'engineering'}],
 'restaurant-reservation': [{'two':'four'}, {'seven':'eight'}, {}],
 'shopping-return': [{'shoes':'boots','small':'large'}, {'larger':'smaller'}, {}],
 'bus-ticket': [{'town':'campus'}, {'next':'last'}, {}],
 'library-card': [{}, {'books':'magazines'}, {'books':'magazines'}],
}
# Context cards vary the NPC's circumstances without changing the core objective.
TWISTS = {
 'lost-luggage':['Your bag has a distinctive tag. The employee needs a clear description.','The baggage office is busy; give concise, specific details.'],
 'flat-hunt':['The studio is furnished, but utilities are not included.','The agent has another viewing soon; prioritize your important questions.'],
 'new-roommate':['Your roommate has early classes tomorrow.','Your roommate is willing to negotiate quiet hours.'],
 'job-interview':['The recruiter values teamwork and concrete examples.','The recruiter is especially interested in how you learn new skills.'],
 'train-delay':['The next connection may require a transfer.','The station is busy; ask for precise information.'],
 'professor-help':['The professor has ten minutes; explain your question clearly.','The professor can offer examples but wants you to try the problem yourself.'],
 'tech-support':['Other students can connect, so explain what happens on your device.','You already tried restarting; describe what changed.'],
 'hotel-desk':['Breakfast is optional; ask about its hours.','The receptionist needs your booking name before continuing.'],
}
