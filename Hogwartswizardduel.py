import random

DEPTH = 3
MAX_ROUNDS = 8

CHARACTERS = {
    1: ["Harry Potter", 100, 100, "Expecto Patronum", 45],
    2: ["Hermione Granger", 90, 120, "Time Turner", 40],
    3: ["Ron Weasley", 110, 90, "Chess Strategy", 40],
    4: ["Draco Malfoy", 95, 105, "Serpent Strike", 55],
    5: ["Dumbledore", 120, 130, "Elder Wand", 70]
}

SPELLS = {
    1: ["Expelliarmus", 25, 10],
    2: ["Incendio", 40, 20],
    3: ["Protego", 0, 15],
    4: ["Episkey", 0, 15]
}


class Wizard:
    def __init__(self, data):
        self.name, self.max_hp, self.max_mana, self.power, self.power_damage = data
        self.hp = self.max_hp
        self.mana = self.max_mana
        self.shield = 0
        self.used = False

    def copy(self):
        w = Wizard([
            self.name, self.max_hp, self.max_mana,
            self.power, self.power_damage
        ])
        w.hp = self.hp
        w.mana = self.mana
        w.shield = self.shield
        w.used = self.used
        return w


def choose_character():
    print("\nCHOOSE YOUR WIZARD")
    for n, c in CHARACTERS.items():
        print(n, c[0], "- HP:", c[1], "Mana:", c[2], "Power:", c[3])

    while True:
        try:
            choice = int(input("Enter choice: "))
            if choice in CHARACTERS:
                return Wizard(CHARACTERS[choice])
        except:
            pass
        print("Invalid choice.")


def moves(w):
    m = [0]

    for n, s in SPELLS.items():
        if w.mana >= s[2]:
            m.append(n)

    if not w.used:
        m.append(5)

    return m


def attack(a, d, move):
    if move == 0:
        a.mana = min(a.max_mana, a.mana + 25)
        return "Recharge"

    if move == 5:
        a.used = True

        if d.hp <= 25:
            d.hp = 0
            return a.power + " - FINISH"

        damage = a.power_damage

        if a.name == "Hermione Granger":
            a.hp = min(a.max_hp, a.hp + 40)
            a.mana = min(a.max_mana, a.mana + 30)

        elif a.name == "Ron Weasley":
            a.shield = 30

    else:
        name, damage, cost = SPELLS[move]
        a.mana -= cost

        if move == 3:
            a.shield = 40
            return name

        if move == 4:
            a.hp = min(a.max_hp, a.hp + 30)
            return name

    if d.shield:
        damage = max(0, damage - d.shield)
        d.shield = 0

    d.hp = max(0, d.hp - damage)
    return a.power if move == 5 else SPELLS[move][0]


def evaluate(ai, player):
    if ai.hp <= 0:
        return -10000
    if player.hp <= 0:
        return 10000
    return (ai.hp - player.hp) * 10 + (ai.mana - player.mana) + ai.shield


def minimax(ai, player, depth, alpha, beta, maximizing):
    if depth == 0 or ai.hp <= 0 or player.hp <= 0:
        return evaluate(ai, player)

    if maximizing:
        best = float("-inf")

        for move in moves(ai):
            a, p = ai.copy(), player.copy()
            attack(a, p, move)

            value = minimax(
                a, p, depth - 1,
                alpha, beta, False
            )

            best = max(best, value)
            alpha = max(alpha, best)

            if beta <= alpha:
                break

        return best

    best = float("inf")

    for move in moves(player):
        a, p = ai.copy(), player.copy()
        attack(p, a, move)

        value = minimax(
            a, p, depth - 1,
            alpha, beta, True
        )

        best = min(best, value)
        beta = min(beta, best)

        if beta <= alpha:
            break

    return best


def ai_move(ai, player):
    best_move = 0
    best_value = float("-inf")

    for move in moves(ai):
        a, p = ai.copy(), player.copy()
        attack(a, p, move)

        value = minimax(
            a, p, DEPTH - 1,
            float("-inf"), float("inf"), False
        )

        if value > best_value:
            best_value = value
            best_move = move

    return best_move


def player_move(player, ai):
    print("\n1. Expelliarmus - 25 damage")
    print("2. Incendio - 40 damage")
    print("3. Protego - Shield")
    print("4. Episkey - Heal")
    print("5.", player.power)
    print("0. Surrender")

    while True:
        try:
            choice = int(input("Enter choice: "))

            if choice == 0:
                return False

            if choice in moves(player):
                print("\nYou used", attack(player, ai, choice))
                return True

        except:
            pass

        print("Invalid move.")

    return True


def game():
    print("\n" + "=" * 50)
    print("          HOGWARTS WIZARD DUEL")
    print("       MINIMAX + ALPHA-BETA PRUNING")
    print("=" * 50)

    player = choose_character()

    choices = [
        c for c in CHARACTERS.values()
        if c[0] != player.name
    ]

    ai = Wizard(random.choice(choices))

    print("\nYou:", player.name)
    print("Your power:", player.power)
    print("AI:", ai.name)
    print("AI power:", ai.power)

    input("\nPress Enter to start...")

    for r in range(1, MAX_ROUNDS + 1):
        print("\nROUND", r)
        print(
            player.name, "HP:", player.hp,
            "Mana:", player.mana
        )
        print(
            ai.name, "HP:", ai.hp,
            "Mana:", ai.mana
        )

        if not player_move(player, ai):
            print("\nYou surrendered. Game Over.")
            return

        if ai.hp <= 0:
            print("\nYOU WIN!")
            return

        move = ai_move(ai, player)
        print("\nAI used", attack(ai, player, move))

        if player.hp <= 0:
            print("\nYOU LOST!")
            return

    print("\nMaximum rounds reached.")

    if player.hp > ai.hp:
        print("YOU WIN!")
    elif ai.hp > player.hp:
        print("YOU LOST!")
    else:
        print("DRAW!")


game()
