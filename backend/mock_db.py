import json

data = {
    "subjects": ["Physics", "Mathematics", "Chemistry"],
    "concepts": {
        # Physics concepts
        "P-01": {"name": "Horizontal/Vertical Independence", "subject": "Physics", "description": "Horizontal and vertical motions are independent in projectile motion."},
        "P-02": {"name": "Gravity Acceleration", "subject": "Physics", "description": "Gravity provides constant downward acceleration of 9.8 m/s²."},
        "P-03": {"name": "Newton's Second Law", "subject": "Physics", "description": "F = ma relates force, mass and acceleration."},
        "P-04": {"name": "Kinetic Energy", "subject": "Physics", "description": "KE = 0.5*m*v² relates mass and velocity to energy."},
        "P-05": {"name": "Velocity vs Speed", "subject": "Physics", "description": "Velocity is a vector; speed is scalar."},
        # Math concepts
        "M-01": {"name": "Quadratic Formula", "subject": "Mathematics", "description": "Solves ax²+bx+c=0 using the quadratic formula."},
        "M-02": {"name": "Derivative Rules", "subject": "Mathematics", "description": "Basic differentiation including power rule, chain rule."},
        "M-03": {"name": "Integration", "subject": "Mathematics", "description": "Anti-derivative and definite integrals."},
        "M-04": {"name": "Trigonometry", "subject": "Mathematics", "description": "sin, cos, tan ratios and identities."},
        "M-05": {"name": "Probability", "subject": "Mathematics", "description": "Basic probability and counting principles."},
        # Chemistry concepts
        "C-01": {"name": "Mole Concept", "subject": "Chemistry", "description": "Avogadro's number and molar mass relationships."},
        "C-02": {"name": "Le Chatelier's Principle", "subject": "Chemistry", "description": "Equilibrium shifts to counteract imposed changes."},
        "C-03": {"name": "Oxidation States", "subject": "Chemistry", "description": "Determining oxidation numbers in compounds."},
        "C-04": {"name": "Organic Functional Groups", "subject": "Chemistry", "description": "Identifying aldehydes, ketones, alcohols, carboxylic acids."},
        "C-05": {"name": "Periodic Trends", "subject": "Chemistry", "description": "Electronegativity, atomic radius trends across periods/groups."},
    },
    "questions": [
        # ── PHYSICS (P-Q01 to P-Q10) ──
        {
            "id": "P-Q01", "subject": "Physics",
            "text": "A ball is thrown horizontally off a 20m cliff at 15 m/s. An identical ball is dropped from the same height simultaneously. Which hits the ground first?",
            "options": [
                {"id": "A", "text": "The thrown ball"},
                {"id": "B", "text": "The dropped ball"},
                {"id": "C", "text": "They hit at the same time"},
                {"id": "D", "text": "Depends on air resistance"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-01", "P-02"],
            "explanation": "Both balls experience the same gravitational acceleration vertically. Horizontal velocity does not affect vertical fall time. They land simultaneously.",
            "diagnostic_rules": {
                "A": {"flags": ["P-01"], "feedback": "Horizontal velocity has no effect on vertical motion. Both balls accelerate downward at the same rate due to gravity and land at the same time."}
            }
        },
        {
            "id": "P-Q02", "subject": "Physics",
            "text": "A car of mass 1000 kg accelerates at 3 m/s². What net force acts on it?",
            "options": [
                {"id": "A", "text": "333 N"},
                {"id": "B", "text": "1003 N"},
                {"id": "C", "text": "3000 N"},
                {"id": "D", "text": "9800 N"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-03"],
            "explanation": "F = ma = 1000 × 3 = 3000 N",
            "diagnostic_rules": {
                "A": {"flags": ["P-03"], "feedback": "You may have divided instead of multiplied. Newton's 2nd Law: F = m × a = 1000 × 3 = 3000 N."},
                "D": {"flags": ["P-03"], "feedback": "9800 N is the weight (m × g). Net force uses the given acceleration, not g."}
            }
        },
        {
            "id": "P-Q03", "subject": "Physics",
            "text": "An object moves from rest and reaches 20 m/s in 4 seconds under constant acceleration. What is the acceleration?",
            "options": [
                {"id": "A", "text": "4 m/s²"},
                {"id": "B", "text": "5 m/s²"},
                {"id": "C", "text": "80 m/s²"},
                {"id": "D", "text": "0.2 m/s²"}
            ],
            "correct_option": "B",
            "concept_tags": ["P-05"],
            "explanation": "a = Δv/t = (20 - 0)/4 = 5 m/s²",
            "diagnostic_rules": {
                "C": {"flags": ["P-05"], "feedback": "You may have multiplied instead of divided. Acceleration = change in velocity ÷ time = 20/4 = 5 m/s²."}
            }
        },
        {
            "id": "P-Q04", "subject": "Physics",
            "text": "A 2 kg object moves at 10 m/s. What is its kinetic energy?",
            "options": [
                {"id": "A", "text": "20 J"},
                {"id": "B", "text": "100 J"},
                {"id": "C", "text": "200 J"},
                {"id": "D", "text": "50 J"}
            ],
            "correct_option": "B",
            "concept_tags": ["P-04"],
            "explanation": "KE = 0.5 × m × v² = 0.5 × 2 × 100 = 100 J",
            "diagnostic_rules": {
                "A": {"flags": ["P-04"], "feedback": "You forgot to square the velocity. KE = 0.5mv² = 0.5 × 2 × 10² = 100 J."},
                "C": {"flags": ["P-04"], "feedback": "You forgot the 0.5 factor. KE = 0.5 × m × v²."}
            }
        },
        {
            "id": "P-Q05", "subject": "Physics",
            "text": "A projectile is launched at 45° with initial speed 20 m/s. What is the horizontal component of its velocity?",
            "options": [
                {"id": "A", "text": "10 m/s"},
                {"id": "B", "text": "14.1 m/s"},
                {"id": "C", "text": "20 m/s"},
                {"id": "D", "text": "28.3 m/s"}
            ],
            "correct_option": "B",
            "concept_tags": ["P-01", "M-04"],
            "explanation": "Horizontal component = v × cos(45°) = 20 × 0.707 ≈ 14.1 m/s",
            "diagnostic_rules": {
                "C": {"flags": ["P-01"], "feedback": "The full speed is only the horizontal component if launched horizontally. At 45°, you must resolve: v_x = v·cos(45°) ≈ 14.1 m/s."}
            }
        },
        {
            "id": "P-Q06", "subject": "Physics",
            "text": "An object is dropped from rest. How far does it fall in the first 3 seconds? (g = 10 m/s²)",
            "options": [
                {"id": "A", "text": "15 m"},
                {"id": "B", "text": "30 m"},
                {"id": "C", "text": "45 m"},
                {"id": "D", "text": "90 m"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-02"],
            "explanation": "s = 0.5 × g × t² = 0.5 × 10 × 9 = 45 m",
            "diagnostic_rules": {
                "B": {"flags": ["P-02"], "feedback": "You likely forgot the 0.5 factor in s = ½gt²."},
                "A": {"flags": ["P-02"], "feedback": "Check your formula. s = ½gt² = ½ × 10 × 9 = 45 m."}
            }
        },
        {
            "id": "P-Q07", "subject": "Physics",
            "text": "Which of the following is a vector quantity?",
            "options": [
                {"id": "A", "text": "Mass"},
                {"id": "B", "text": "Temperature"},
                {"id": "C", "text": "Velocity"},
                {"id": "D", "text": "Speed"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-05"],
            "explanation": "Velocity has both magnitude and direction, making it a vector. Speed is scalar (magnitude only).",
            "diagnostic_rules": {
                "D": {"flags": ["P-05"], "feedback": "Speed is scalar — it only has magnitude. Velocity is the vector equivalent as it also has direction."}
            }
        },
        {
            "id": "P-Q08", "subject": "Physics",
            "text": "By Newton's Third Law, if you push a wall with 50 N, the wall pushes you back with:",
            "options": [
                {"id": "A", "text": "0 N"},
                {"id": "B", "text": "25 N"},
                {"id": "C", "text": "50 N"},
                {"id": "D", "text": "100 N"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-03"],
            "explanation": "Newton's 3rd Law: every action has an equal and opposite reaction. The wall pushes back with exactly 50 N.",
            "diagnostic_rules": {
                "A": {"flags": ["P-03"], "feedback": "A rigid wall always exerts a reaction force. Newton's 3rd Law: action = reaction = 50 N."}
            }
        },
        {
            "id": "P-Q09", "subject": "Physics",
            "text": "A body in uniform circular motion has constant:",
            "options": [
                {"id": "A", "text": "Velocity"},
                {"id": "B", "text": "Acceleration"},
                {"id": "C", "text": "Speed"},
                {"id": "D", "text": "Direction"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-05"],
            "explanation": "In uniform circular motion speed is constant, but velocity changes direction continuously.",
            "diagnostic_rules": {
                "A": {"flags": ["P-05"], "feedback": "Velocity is a vector. Even if speed is constant, the direction changes continuously, so velocity changes. Only speed is constant."}
            }
        },
        {
            "id": "P-Q10", "subject": "Physics",
            "text": "Work done by a force is zero when the force is applied at what angle to displacement?",
            "options": [
                {"id": "A", "text": "0°"},
                {"id": "B", "text": "45°"},
                {"id": "C", "text": "90°"},
                {"id": "D", "text": "180°"}
            ],
            "correct_option": "C",
            "concept_tags": ["P-04"],
            "explanation": "W = F·d·cos(θ). At 90°, cos(90°)=0, so W=0.",
            "diagnostic_rules": {
                "A": {"flags": ["P-04"], "feedback": "At 0°, force and displacement are parallel — maximum work is done. Work is zero only at 90°."}
            }
        },

        # ── MATHEMATICS (M-Q01 to M-Q10) ──
        {
            "id": "M-Q01", "subject": "Mathematics",
            "text": "What are the roots of x² - 5x + 6 = 0?",
            "options": [
                {"id": "A", "text": "x = 2, x = 3"},
                {"id": "B", "text": "x = -2, x = -3"},
                {"id": "C", "text": "x = 1, x = 6"},
                {"id": "D", "text": "x = 5, x = 1"}
            ],
            "correct_option": "A",
            "concept_tags": ["M-01"],
            "explanation": "Factor: (x-2)(x-3)=0, so x=2 or x=3.",
            "diagnostic_rules": {
                "B": {"flags": ["M-01"], "feedback": "You negated the signs. The equation x² - 5x + 6 = 0 factors as (x-2)(x-3) = 0, giving x = 2 and x = 3, not -2 and -3."}
            }
        },
        {
            "id": "M-Q02", "subject": "Mathematics",
            "text": "What is d/dx of x³?",
            "options": [
                {"id": "A", "text": "x²"},
                {"id": "B", "text": "3x²"},
                {"id": "C", "text": "3x³"},
                {"id": "D", "text": "x⁴/4"}
            ],
            "correct_option": "B",
            "concept_tags": ["M-02"],
            "explanation": "Power rule: d/dx(xⁿ) = n·xⁿ⁻¹. So d/dx(x³) = 3x².",
            "diagnostic_rules": {
                "A": {"flags": ["M-02"], "feedback": "You decreased the power but forgot to bring down the coefficient. Power rule: n·xⁿ⁻¹ = 3x²."},
                "D": {"flags": ["M-02"], "feedback": "That looks like integration (anti-derivative), not differentiation. d/dx(x³) = 3x²."}
            }
        },
        {
            "id": "M-Q03", "subject": "Mathematics",
            "text": "What is ∫ 2x dx?",
            "options": [
                {"id": "A", "text": "2"},
                {"id": "B", "text": "x²"},
                {"id": "C", "text": "x² + C"},
                {"id": "D", "text": "2x² + C"}
            ],
            "correct_option": "C",
            "concept_tags": ["M-03"],
            "explanation": "∫2x dx = 2·(x²/2) + C = x² + C",
            "diagnostic_rules": {
                "D": {"flags": ["M-03"], "feedback": "You forgot to divide by the new power. ∫2x dx = 2·x²/2 + C = x² + C, not 2x²."},
                "A": {"flags": ["M-03"], "feedback": "That's the derivative of 2x, not the integral. ∫2x dx = x² + C."}
            }
        },
        {
            "id": "M-Q04", "subject": "Mathematics",
            "text": "What is sin(30°)?",
            "options": [
                {"id": "A", "text": "√3/2"},
                {"id": "B", "text": "1/2"},
                {"id": "C", "text": "1/√2"},
                {"id": "D", "text": "√3"}
            ],
            "correct_option": "B",
            "concept_tags": ["M-04"],
            "explanation": "sin(30°) = 1/2. Standard trigonometric value.",
            "diagnostic_rules": {
                "A": {"flags": ["M-04"], "feedback": "√3/2 is cos(30°), not sin(30°). Remember: sin(30°) = 1/2 and cos(30°) = √3/2."}
            }
        },
        {
            "id": "M-Q05", "subject": "Mathematics",
            "text": "The probability of getting heads twice when flipping a fair coin twice is:",
            "options": [
                {"id": "A", "text": "1/2"},
                {"id": "B", "text": "1/4"},
                {"id": "C", "text": "3/4"},
                {"id": "D", "text": "1"}
            ],
            "correct_option": "B",
            "concept_tags": ["M-05"],
            "explanation": "P(HH) = 1/2 × 1/2 = 1/4. Independent events multiply.",
            "diagnostic_rules": {
                "A": {"flags": ["M-05"], "feedback": "You may have calculated the probability for just one flip. For two independent flips: P(HH) = ½ × ½ = ¼."}
            }
        },
        {
            "id": "M-Q06", "subject": "Mathematics",
            "text": "What is the slope of the line y = 3x - 7?",
            "options": [
                {"id": "A", "text": "-7"},
                {"id": "B", "text": "3"},
                {"id": "C", "text": "7"},
                {"id": "D", "text": "1/3"}
            ],
            "correct_option": "B",
            "concept_tags": ["M-02"],
            "explanation": "In y = mx + b, m is the slope. Here m = 3.",
            "diagnostic_rules": {
                "A": {"flags": ["M-02"], "feedback": "-7 is the y-intercept (b), not the slope. The slope m = 3 in y = mx + b."}
            }
        },
        {
            "id": "M-Q07", "subject": "Mathematics",
            "text": "If f(x) = x² + 3, what is f'(x)?",
            "options": [
                {"id": "A", "text": "x"},
                {"id": "B", "text": "2x + 3"},
                {"id": "C", "text": "2x"},
                {"id": "D", "text": "x² "}
            ],
            "correct_option": "C",
            "concept_tags": ["M-02"],
            "explanation": "d/dx(x²) = 2x. The derivative of the constant 3 is 0.",
            "diagnostic_rules": {
                "B": {"flags": ["M-02"], "feedback": "The derivative of the constant 3 is 0, not 3. So f'(x) = 2x + 0 = 2x."}
            }
        },
        {
            "id": "M-Q08", "subject": "Mathematics",
            "text": "Solve: 2x + 5 = 15",
            "options": [
                {"id": "A", "text": "x = 5"},
                {"id": "B", "text": "x = 10"},
                {"id": "C", "text": "x = 4"},
                {"id": "D", "text": "x = 7.5"}
            ],
            "correct_option": "A",
            "concept_tags": ["M-01"],
            "explanation": "2x = 15 - 5 = 10 → x = 5",
            "diagnostic_rules": {
                "B": {"flags": ["M-01"], "feedback": "You forgot to solve for x. After subtracting 5: 2x = 10i, then divide by 2: x = 5."}
            }
        },
        {
            "id": "M-Q09", "subject": "Mathematics",
            "text": "cos(90°) = ?",
            "options": [
                {"id": "A", "text": "1"},
                {"id": "B", "text": "-1"},
                {"id": "C", "text": "0"},
                {"id": "D", "text": "√2/2"}
            ],
            "correct_option": "C",
            "concept_tags": ["M-04"],
            "explanation": "cos(90°) = 0. Standard trigonometric value.",
            "diagnostic_rules": {
                "A": {"flags": ["M-04"], "feedback": "cos(0°) = 1, not cos(90°). The cosine function is 0 at 90°."}
            }
        },
        {
            "id": "M-Q10", "subject": "Mathematics",
            "text": "A bag has 3 red and 2 blue balls. What is the probability of picking a red ball?",
            "options": [
                {"id": "A", "text": "2/5"},
                {"id": "B", "text": "3/2"},
                {"id": "C", "text": "3/5"},
                {"id": "D", "text": "1/5"}
            ],
            "correct_option": "C",
            "concept_tags": ["M-05"],
            "explanation": "P(red) = 3/(3+2) = 3/5",
            "diagnostic_rules": {
                "A": {"flags": ["M-05"], "feedback": "2/5 is the probability of picking blue, not red. P(red) = 3 red / 5 total = 3/5."}
            }
        },

        # ── CHEMISTRY (C-Q01 to C-Q10) ──
        {
            "id": "C-Q01", "subject": "Chemistry",
            "text": "How many moles are in 44 g of CO₂? (Molar mass of CO₂ = 44 g/mol)",
            "options": [
                {"id": "A", "text": "0.5 mol"},
                {"id": "B", "text": "1 mol"},
                {"id": "C", "text": "2 mol"},
                {"id": "D", "text": "44 mol"}
            ],
            "correct_option": "B",
            "concept_tags": ["C-01"],
            "explanation": "Moles = mass/molar mass = 44/44 = 1 mol",
            "diagnostic_rules": {
                "C": {"flags": ["C-01"], "feedback": "You may have divided by a different value. Moles = mass ÷ molar mass = 44 ÷ 44 = 1 mol."}
            }
        },
        {
            "id": "C-Q02", "subject": "Chemistry",
            "text": "In a reaction at equilibrium, if we increase the concentration of a reactant, Le Chatelier's Principle predicts:",
            "options": [
                {"id": "A", "text": "The equilibrium shifts to the left (toward reactants)"},
                {"id": "B", "text": "The equilibrium shifts to the right (toward products)"},
                {"id": "C", "text": "No change occurs"},
                {"id": "D", "text": "The reaction stops"}
            ],
            "correct_option": "B",
            "concept_tags": ["C-02"],
            "explanation": "Adding reactant stresses the system; it shifts right to consume the extra reactant and re-establish equilibrium.",
            "diagnostic_rules": {
                "A": {"flags": ["C-02"], "feedback": "Shifting left would produce more reactants, worsening the stress. Le Chatelier's principle says the system counteracts the change by shifting RIGHT to consume the added reactant."}
            }
        },
        {
            "id": "C-Q03", "subject": "Chemistry",
            "text": "What is the oxidation state of sulfur in H₂SO₄?",
            "options": [
                {"id": "A", "text": "+2"},
                {"id": "B", "text": "+4"},
                {"id": "C", "text": "+6"},
                {"id": "D", "text": "-2"}
            ],
            "correct_option": "C",
            "concept_tags": ["C-03"],
            "explanation": "H₂SO₄: 2(+1) + S + 4(-2) = 0 → 2 + S - 8 = 0 → S = +6",
            "diagnostic_rules": {
                "B": {"flags": ["C-03"], "feedback": "In H₂SO₄: H is +1 each (×2=+2), O is -2 each (×4=-8). To balance: S = +6, not +4."},
                "D": {"flags": ["C-03"], "feedback": "-2 is the oxidation state of oxygen here, not sulfur. Solve the equation: 2(+1) + S + 4(-2) = 0 → S = +6."}
            }
        },
        {
            "id": "C-Q04", "subject": "Chemistry",
            "text": "Which functional group is present in ethanol (CH₃CH₂OH)?",
            "options": [
                {"id": "A", "text": "Ketone"},
                {"id": "B", "text": "Aldehyde"},
                {"id": "C", "text": "Carboxylic acid"},
                {"id": "D", "text": "Alcohol (-OH)"}
            ],
            "correct_option": "D",
            "concept_tags": ["C-04"],
            "explanation": "The -OH at the end of the carbon chain characterizes ethanol as an alcohol.",
            "diagnostic_rules": {
                "B": {"flags": ["C-04"], "feedback": "An aldehyde has a -CHO group at the end. Ethanol has a hydroxyl -OH group attached to a carbon chain — it is an alcohol."}
            }
        },
        {
            "id": "C-Q05", "subject": "Chemistry",
            "text": "Across a period in the periodic table (left to right), atomic radius generally:",
            "options": [
                {"id": "A", "text": "Increases"},
                {"id": "B", "text": "Decreases"},
                {"id": "C", "text": "Stays the same"},
                {"id": "D", "text": "First increases then decreases"}
            ],
            "correct_option": "B",
            "concept_tags": ["C-05"],
            "explanation": "Increasing nuclear charge across a period attracts electrons more strongly, shrinking the atomic radius.",
            "diagnostic_rules": {
                "A": {"flags": ["C-05"], "feedback": "Atomic radius increases DOWN a group, not across a period. Moving left to right across a period, the nuclear charge increases pulling electrons closer — radius decreases."}
            }
        },
        {
            "id": "C-Q06", "subject": "Chemistry",
            "text": "How many molecules are in 1 mole of water?",
            "options": [
                {"id": "A", "text": "6.022 × 10²³"},
                {"id": "B", "text": "18"},
                {"id": "C", "text": "6.022 × 10¹⁸"},
                {"id": "D", "text": "1000"}
            ],
            "correct_option": "A",
            "concept_tags": ["C-01"],
            "explanation": "By definition, 1 mole = Avogadro's number = 6.022 × 10²³ particles.",
            "diagnostic_rules": {
                "B": {"flags": ["C-01"], "feedback": "18 is the molar mass of water in g/mol, not the number of molecules. 1 mole contains 6.022 × 10²³ molecules (Avogadro's number)."}
            }
        },
        {
            "id": "C-Q07", "subject": "Chemistry",
            "text": "In the reaction: N₂ + 3H₂ ⇌ 2NH₃, increasing pressure will:",
            "options": [
                {"id": "A", "text": "Shift equilibrium left"},
                {"id": "B", "text": "Shift equilibrium right"},
                {"id": "C", "text": "Have no effect"},
                {"id": "D", "text": "Stop the reaction"}
            ],
            "correct_option": "B",
            "concept_tags": ["C-02"],
            "explanation": "There are 4 moles of gas on the left vs 2 on the right. Increasing pressure shifts equilibrium toward fewer moles of gas (right).",
            "diagnostic_rules": {
                "A": {"flags": ["C-02"], "feedback": "Shifting left produces more gas (4 moles), which would increase pressure further. Le Chatelier's says the system shifts to reduce pressure — that means toward fewer moles, which is the right side (2 moles NH₃)."}
            }
        },
        {
            "id": "C-Q08", "subject": "Chemistry",
            "text": "In the compound MnO₂, what is the oxidation state of Mn?",
            "options": [
                {"id": "A", "text": "+2"},
                {"id": "B", "text": "+3"},
                {"id": "C", "text": "+4"},
                {"id": "D", "text": "-4"}
            ],
            "correct_option": "C",
            "concept_tags": ["C-03"],
            "explanation": "Mn + 2(−2) = 0 → Mn = +4",
            "diagnostic_rules": {
                "A": {"flags": ["C-03"], "feedback": "In MnO₂, oxygen is -2 × 2 = -4 total. For the compound to be neutral: Mn = +4, not +2."}
            }
        },
        {
            "id": "C-Q09", "subject": "Chemistry",
            "text": "Which of the following contains a carboxylic acid functional group?",
            "options": [
                {"id": "A", "text": "Methanol (CH₃OH)"},
                {"id": "B", "text": "Acetaldehyde (CH₃CHO)"},
                {"id": "C", "text": "Acetic acid (CH₃COOH)"},
                {"id": "D", "text": "Acetone (CH₃COCH₃)"}
            ],
            "correct_option": "C",
            "concept_tags": ["C-04"],
            "explanation": "Carboxylic acids contain -COOH. Acetic acid (CH₃COOH) has this group.",
            "diagnostic_rules": {
                "B": {"flags": ["C-04"], "feedback": "CH₃CHO is an aldehyde — it has a -CHO group. Carboxylic acids have -COOH, which is present in acetic acid (CH₃COOH)."}
            }
        },
        {
            "id": "C-Q10", "subject": "Chemistry",
            "text": "Which element has the highest electronegativity?",
            "options": [
                {"id": "A", "text": "Oxygen"},
                {"id": "B", "text": "Chlorine"},
                {"id": "C", "text": "Nitrogen"},
                {"id": "D", "text": "Fluorine"}
            ],
            "correct_option": "D",
            "concept_tags": ["C-05"],
            "explanation": "Fluorine (F) is the most electronegative element on the Pauling scale (3.98).",
            "diagnostic_rules": {
                "A": {"flags": ["C-05"], "feedback": "Oxygen is highly electronegative (3.44), but Fluorine is the most electronegative element of all (3.98)."}
            }
        }
    ]
}

import os, json
out_path = os.path.join(os.path.dirname(__file__), "data.json")
with open(out_path, "w") as f:
    json.dump(data, f, indent=2)
print(f"Saved {len(data['questions'])} questions across {len(data['subjects'])} subjects to data.json")
