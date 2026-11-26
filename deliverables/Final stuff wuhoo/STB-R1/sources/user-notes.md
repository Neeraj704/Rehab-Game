# User-provided source notes

Received on **12 November 2026**. These are the user's supplied text transcripts and written materials, preserved as historical sources. **No original audio files were provided.** The transcripts describe ideas; their numerical examples are not measured prototype results.

The user asked for an in-depth understanding of the complete project, research and context preparation for future tasks, moving the supplied PDF into this directory, and keeping the workspace organized. The user has not yet requested a game, firmware, or physical implementation.

## Audio 1

Project ka problem statement yeh hai ki jo logon ko haath mein jaise chot lag jaati hai ya phir jinko physiotherapy ki zaroorat hoti hai, unke hand movements mein restrictions aa jaate hain, unke muscle mein restrictions aa jaate hain, unke bone mein ya chot-vot lag jaati hai. To usko theek karne ke liye doctors prescribe karte hain unko hand exercises, ya phir unko physiotherapy sessions ke liye bulaate hain, ya phir unko koi ball squeeze ya phir hand strength karne waala jo spring waala ek device hota hai, woh dete hain, taaki woh apna dheere-dheere apne haathon ka jo grip hota hai, woh strengthen kar sakein.

Ab uske liye ek interactive game bana rahe hain, taaki jaise-jaise in jo aise patients hain, jinko aisi problems hain, unko theek karne ke liye doctor aise games yeh product advice kar sakte hain. Aur jab jo woh product use karenge, to woh ek tarah se interactive hoga taaki usmein game chalega to woh achche se unko yeh samjha sakein ki unka progress level kya hai, kaise chal raha hai. Unhone starting se lekar abhi tak unko kya-kya changes aaye hain. To woh saari cheezein woh game unhein detect karke bata sakta hai, compute karke bata sakta hai.

Ismein basically do features do main components rahenge: ek to physical game rahega aur ek ball ka game rahega jo ek jo laptop pe chal raha hoga, ek woh hoga—digital aur physical. Physical mein hoga ball hogi, squeeze karne waali jo ball hoti hai woh hogi, usmein force ka sensor laga rahega jisse woh force detect karega jab aap usko squeeze karoge. Jab aap usko—to jab jo patient hai woh haath mein squeeze karega, to woh game automatically uske andar jo game mein character chal raha hoga jo digital hoga, woh agar zyada force hai to zyada high jump karega aur agar kam force hai to kam high jump karega.

Woh jaise Mario ka game hota hai, usmein alag-alag obstacles hote hain, aap usmein jo bhi key dabaake usmein jump karta hai woh, hai na? Ab woh fixed rehta hai. Humaare mein kya hoga? Alag-alag obstacles rahenge. Maan lo jo obstacle hai woh ekdam neeche hai, to game mein dekh ke usko patient ko samajh mein aa raha hai ki mujhe dheere se ball ko press karni hai, to woh dheere se ball ko press karega. Ab woh dheere se press karega to woh ek range rahega ki itne Newton se itna Newton tak agar force rahega to woh aage level pe badhega. Agar usse upar-neeche hoga to woh nahin badhega aur game khatam ho jaayegi wahin pe, theek hai?

## Audio 2

Ab usne game start hui, usne woh ball ko squeeze kiya. Aage obstacle hai beech mein hai kahin, to usne utna hi force lagaaya jitna usmein lag rakha hai, theek hai? Ab jaise hi usne ball squeeze kiya, do scenario ban sakte hain: ya to usne bahut tez se kar diya to woh bahut upar chala gaya, ya phir usne bahut dheeme se kiya to woh bilkul nahin utha, theek hai? Ab usne agar in donon mein se koi sa bhi choose kiya to game aage nahin badhegi aur usko retry karne ka mauka milega. Agar woh same usi range mein jitne range mein obstacle ko jump kar sakta hai woh character, utne range mein usne ball ko squeeze kar li, to woh game aage badh jaayega aur naya obstacle aa jaayega, okay?

## Audio 3

Ab ismein light ka ek light lagegi jo ball mein lagegi, theek hai? Arduino pe abhi jab bhi bana matlab Arduino pe bana lo ya ball pe bana lo, Upasana ne kya ideate kiya tha ki ek strip light lagi hogi ball ke upar. Agar patient sahi force laga raha hai to green light jalegi, agar usne almost sahi laga raha hai to yellow light jalegi, agar bilkul galat hi range mein jaa raha hai to woh red light jalegi, theek hai? Yeh humaara ek feature hai.

Main cheez humaare force sensor rahenge jo ball ke andar hogi aur usmein ek to sir sir ko jo humne bataaya tha ki sir usmein usmein yeh dekhna ki jo force sensor hai woh sense kahaan se karega? Outer body se karega ya khaali middle pe karega? Sensor kitna bada lagega? Woh kitna precision se woh kar sakta hai? Woh saari cheezein bhi mention karni hain, theek hai?

## Audio 4

Ab about ho gaya, physical design bata diya, requirements bata di. Requirements mein force sensor ki requirement hogi, data chip jo bhi hota hai usmein jismein force woh collect karke woh jismein code rehta hai aur woh game mein daalega woh cheez jo data collect ho rahi hai woh daalega jo microchip waala jo bhi hota hai. Woh rahega, light waala component rahega, aur bas, theek hai?

Ek sound ka bhi hai. Sound hum physical mein nahin daalenge, hum digital mein daalenge. To jab game banaayenge to usmein sound dalegi to usmein woh bata dena ki Figma mein dal sakti hai kyunki Figma mein option nahin dekha hai maine. Agar website mein dalegi to website hum bana lenge, theek hai? Mujhe usmein koi dikkat nahin hai.

Workflow mein yahi rahega ki patient ke haath mein ball hai, patient ne game on ki, patient ne ball squeeze kiya, jo force sensor hai usne force detect kiya, detect karne ke baad usne compute kiya, theek hai? Jo usmein microchip jo bhi sensor rahega woh kiya, data collect kiya, usne game mein daali, game ko pata chala ki itna force laga hai to utne hisaab se character utna high jump karega, theek hai? Jump karne ke baad woh game aage badhegi ya phir game lose hoga woh force ke upar depend karega.

Ab jab yeh game khatam ho jaayegi, session khatam ho jaayega, to progress report ek banegi jo humein patient ke usne kitna achche se perform kiya woh bataayega. Ki aapne last game se itna aapne strength woh kiya, like itni strength aapki increase hui, itna precision se aapne game jeeta, khela, itne points aaye jo bhi hote hain woh saare options rahenge. To woh game data itna hi dega, theek hai?

Ab jo game ke andar waala jo coding waala hoga woh Newton mein kaam karega, theek hai? Ki jo code mein rahega ki itne Newton se itne Newton tak itna high jump karega, itne Newton se itna Newton tak itna high jump karega, woh game ke andar hoga. Yeh Newton waala system usko patient ko nahin dikhaana hai, yeh humein dikhaana hai bas, theek hai?

## Project Brief: Smart Therapy Ball – An IoT-Based Hand Rehabilitation Game

### 1. Project Overview

The project focuses on developing a smart, squeezable therapy ball that combines physical hand-strengthening exercises with interactive gaming. It is designed for individuals recovering from hand or wrist injuries, older adults experiencing reduced grip strength, and people undergoing physiotherapy.

The ball is equipped with a force sensor that detects the pressure applied when squeezed and transmits the readings to a digital game through a microcontroller. The applied force determines the actions of an on-screen character, making physical exercise interactive and engaging. The system also tracks repetitions, force levels and performance over time, allowing users to monitor their progress.

### 2. Idea & Concept

The idea is to transform repetitive hand-strengthening exercises into an engaging, game-based experience.

The user squeezes the ball to control a character in a digital game. The stronger the squeeze, the higher the character jumps, allowing it to cross obstacles of different heights.

- Low force: The character makes a smaller jump to cross lower obstacles.
- High force: The character makes a higher jump to overcome taller obstacles.
- Target achieved: The character successfully crosses the obstacle and moves forward.
- Target not achieved: The character fails to clear the obstacle, and the game provides feedback.

The game also incorporates adaptive difficulty, adjusting force targets according to the user's performance within physiotherapist-approved limits. This creates a connection between physical movement, digital interaction and measurable progress.

### 3. Requirements

#### A. Physical Product

- A compact, soft and ergonomic squeezable ball.
- An integrated force sensor to measure applied pressure.
- An internal enclosure for electronic components.
- Comfortable grip and suitable dimensions for different hand sizes.
- Durable materials suitable for repeated squeezing.

#### B. Electronic Components

- Force sensor to detect squeeze pressure.
- Microcontroller to process sensor readings.
- Communication module or connectivity for transmitting data to the game.
- Power supply and internal electronic assembly.

#### C. Digital Interface & Game

- An interactive game featuring a character and obstacles.
- Real-time character movement based on squeeze force.
- Adjustable force targets and difficulty levels.
- Visual or audio feedback for successful and unsuccessful attempts.
- A progress dashboard displaying force readings, repetitions and performance trends.

### 4. Workflow

The system follows three main stages: Collect, Compute and Communicate.

#### 1. Collect – User Input & Sensing

- The user holds and squeezes the therapy ball.
- The force sensor detects the applied pressure.
- The system records squeeze force, duration and number of repetitions.

#### 2. Compute – Processing

- The microcontroller reads and processes the sensor data.
- The measured force is compared with the predefined target.
- The system calculates performance and determines the corresponding game action.
- Game difficulty and force targets can be adjusted according to recorded performance.

#### 3. Communicate – Game Response & Feedback

- The processed data is transmitted to the digital game.
- The character jumps according to the force applied.
- The game provides immediate visual or audio feedback.
- Performance, repetitions and force readings are recorded for progress tracking.

Overall System Flow:

User squeezes ball → Force sensor detects pressure → Microcontroller processes data → Data transmitted to game → Character responds → Feedback and progress recorded.

### 5. Physical Design

The physical component is designed as a compact, handheld therapy ball that encourages comfortable and repeated squeezing movements.

The form should accommodate different hand sizes and provide a secure, comfortable grip, particularly for users with limited hand strength or mobility.

Key physical design considerations:

- Ergonomics: A form that fits comfortably in the palm and supports natural squeezing movements.
- Material: Soft, flexible and durable material that allows repeated compression and returns to its original shape.
- Sensor Integration: Secure placement of the force sensor to accurately detect variations in applied pressure.
- Electronics Enclosure: A protected internal space for the microcontroller, connectivity components and power supply.
- Accessibility: Lightweight, portable and easy to hold, operate and release.
- Durability: Construction that withstands repeated compression during exercise sessions.

The physical ball and digital game work together as one integrated system, connecting hand movements with interactive feedback.

Project Objective: To make hand-strengthening exercises more engaging, measurable and interactive by combining ergonomic product design, IoT technology and gamified digital interaction.

## Later user correction 1: The Physics of Sensor Placement (The Professor's Question)

The user introduced both corrections as fixes for “air pressure, flappy bird design.”

**The Issue:** A standard flat Force-Sensitive Resistor (FSR) placed in the center or on one side of a foam/silicone ball suffers from directional bias and elastomer damping. If the patient squeezes perpendicular to the sensor face, or if the foam absorbs the shear stress unevenly, a 20N squeeze might read as 5N.

**Alternative Frameworks to Consider:**

**Barometric/Air-Pressure Sensing (Pneumatic Core):** Using an airtight bladder inside the ball connected to a barometric pressure sensor (like an MPS20N0040D or BME280). No matter where or how the patient squeezes the outer body, internal air pressure increases uniformly ($P = F/A$), giving 360-degree omnidirectional precision without dead zones.

**Multi-Zone FSR Array vs. Mechanical Plunger:** If sticking to FSRs, wrapping a ring of 3–4 FSRs around an internal rigid core, or designing an internal mechanical concentrator so outer-body compression funnels directly onto the active sensing area.

## Later user correction 2: Gameplay Loop Conflict (Over-Squeezing vs. Obstacle Clearance)

**The Contradiction:** In standard platformers (and the written brief), "Low force = small jump for low obstacles; High force = high jump for tall obstacles." However, Audio 1 & 2 state that if an obstacle is low and the patient squeezes too hard (jumps too high), they fail the obstacle and have to retry.

**Why This Matters:** Visually, if a character jumps higher than a low ground obstacle, they would naturally clear it in normal physics. If the clinical goal is precision force modulation (teaching the patient to apply exact graded force, not just maximum smash force), the visual obstacle needs to reflect a window—such as jumping through a gap in a wall (like Flappy Bird pipes or rings at varying heights)—so jumping too high hits the top ceiling and jumping too low hits the bottom wall. That makes the "Green/Yellow/Red" Newton window visually intuitive to the patient.

## Preparation instruction

“Make perfect files for context and all if you want to, separate everything, keep this directory very hot and good. Get ready for everything that's about to come.”

The original PDF path supplied was `/home/neeraj/Downloads/Smart Hand Rehabilitation Game.pdf`. It was moved into the workspace root as requested.

## Interpretation notes kept outside the historical source

The canonical context applies the gap correction and uses pneumatic sensing as the revised direction. It qualifies the source's “360-degree precision” wording: uniform pressure transmission is not a validated pressure-to-force conversion. See [hardware](../docs/hardware.md). This note does not alter the source claims above.
