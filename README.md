# Mutations — v0.24.0 (NeoForge, Minecraft 26.3)

Every player is born with a random, permanent mutation. Use your powers to earn mastery XP,
level up, spend stat points, and evolve secondary mutations.
See **DESIGN.md** for every mutation, ability and secondary.

## New in v0.24.0: eight new places and better villages

- **Eight new places** to find, from a crashed plane to a station above the clouds. See **Places to find** below.
- **Four new enemies and two new bosses:** Mutant Hunters and their Captain, Temple Sentinels, the Arena Champion and the Leviathan.
- **Black Market dealers**, and people to rescue. Save four and the Haven's Quartermaster and Gene-Smith give you better trades.
- **Every new village has a proper center** (town hall with a clock tower, windmill, clinic, market square, watchtower and two-story houses) and a wall with gates and corner towers, in all five village styles.
- **The Relic of the First Mutant** makes your Omega ultimate recharge 30% faster.
- **Lift:** a block that carries you to the next lift straight above or below.
- New places and villages appear only in parts of the world nobody has explored yet. Structure maps bought before this update may point to the wrong spot.

## New in v0.23.0: the Conjurer and the Transformer

- **Conjurer:** spirit creatures fight for you. Six to earn, two out at once, and a dragon for an ultimate.
- **Transformer:** defeat creatures to learn their DNA, then turn into them. Eight forms, and one that's all of them together.

Each has 8 secondaries, a weapon, a Catalyst, a Gene Lab and its own look.

## New in v0.22.0: the big rebuild

- **The Mutant Haven is a whole town** under a glowing Heart Tree, with 12 houses, a market, a forge, a training ring and seven new kinds of resident.
- **The Containment Prison is a fortress** over an underground panopticon.
- **Meteor Craters** hold a split meteorite, a drilling rig and an abandoned camp.
- **Gene Labs** are full compounds: a ruined building, a dome and two basements.
- **15 new decoration blocks**: glow panels, monitors, glowcaps, Heart Crystal and more.
- The land is leveled for these builds, they face random directions, and they always keep their distance from each other.
  Rebuilt places appear only in parts of the world nobody has explored yet.

## What's in this version

- **All 35 base mutations:** Regenerator, Kinetic Mind, Stormcaller, Phaser, Cryo, Blinker,
  Colossus, Siren, Absorber, Chameleon, Pyro, Host, Bullet, Fierce Wings, and (new in v0.19) Shadow, Radiation,
  Luminary, Magnetar, Venom, Verdant, Earthshaper, Beastcaller, Chrono, Swarm, Graviton, Tidecaller, Crystalline,
  Elastic, Soulbinder, Micro, Tax Man and Landlord, Lore Keeper, and (new in v0.23) Conjurer and Transformer.
- **280 secondary mutations** (8 per base). At mastery levels **10, 25 and 50** you're offered
  3 random ones from your base's list and pick one.
- **Stats:** Strength, Vitality, Agility, Endurance, Luck, Mutation. +3 points per mastery level,
  no caps. **Respec** refunds everything for 30 Minecraft XP levels.
- **Mutation screen (M)** with two tabs: *Mutation* (abilities, secondaries, rolls) and *Stats*.
- **HUD** (top-left): abilities and cooldowns, plus meters like Absorber charge and the Host's hunger.
- Kinetic Mind: smooth telekinesis; thrown blocks set into the world where they land.

## Controls (rebind in Options → Controls → Mutations)

| Key | Action |
|---|---|
| M | Open mutation screen |
| R, V, G, B, N, K | Ability 1–6 (base abilities first, then secondary ones, in order) |
| U / J | Phaser speed tier up / down |
| Z | Omega ultimate (mastery level 75+) |
| H | Hide or show your mutation's look |

Other controls:
- **Rainwalker / Flame Flight:** double-tap jump to take off (Flame Flight launches you automatically), hold forward to fly where you look.
- **Pyro:** sneak + right-click a lava bucket to drink it. With Hearthbound, right-click coal to eat it.
- **Host:** walk into a wall while holding forward to climb. Shapeless: sneak into a 1-block gap to crawl.
- **Chameleon:** sneak and stand still to turn invisible.
- **Pocket Space (Blinker):** button on the mutation screen.

## Commands (operators only, i.e. cheats on in single player)

`<players>` can be a name, `@s` (yourself), `@a` (everyone), etc. Tab-complete shows every id.

| Command | What it does |
|---|---|
| `/mutation list` | List every base mutation |
| `/mutation list <mutation>` | List that base's secondary mutations |
| `/mutation info [player]` | Mutations, secondaries, mastery, stats, cooldowns |
| `/mutation set <players> <mutation>` | Set the base mutation (clears secondaries) |
| `/mutation add <players> <mutation>` | Add an extra base mutation (max 4) |
| `/mutation remove <players> <mutation>` | Remove a base mutation |
| `/mutation clear <players>` | Remove all mutations |
| `/mutation reroll <players>` | New random base mutation |
| `/mutation secondary add <players> <secondary>` | Give a secondary mutation |
| `/mutation secondary remove <players> <secondary>` | Remove a secondary mutation |
| `/mutation secondary clear <players>` | Remove all secondaries |
| `/mutation roll <players>` | Offer a secondary roll right now (ignores level) |
| `/mutation learn <players>` | Teach every Transformer form |
| `/mutation cooldowns reset <players>` | Make every ability (and the Omega ultimate) ready now |
| `/mutation ultimate <players>` | Fire their Omega ultimate now (ignores level and cooldown) |
| `/mutation mastery set <players> <level>` | Set mastery level |
| `/mutation mastery add <players> <levels>` | Add (or with a negative number, remove) levels |
| `/mutation mastery xp <players> <amount>` | Give mastery XP |
| `/mutation mastery reset <players>` | Back to level 1, no stats or points |
| `/mutation statpoints set <players> <amount>` | Set unspent stat points |
| `/mutation stats set <players> <stat> <amount>` | Set a stat directly |
| `/mutation stats respec <players>` | Free respec (refund all points) |
| `/mutation transport` / `outpost` / `town` / `market` / `arena` / `temple` / `sunken_lab` / `sky_station` | Build that place where you stand (add 0 to 3 to choose which way it faces) |
| `/mutation lab <mutation>` / `crater` / `haven` / `prison` | Build that structure where you stand (add 0 to 3 to choose which way it faces) |

Testing tip: `/mutation set @s cryo`, `/mutation mastery set @s 50`, then open the screen (M) to roll secondaries.

## Building

Push to GitHub and download the jar from the **Actions** tab (see `.github/workflows/build.yml`),
or build locally with JDK 25: `gradlew.bat build` → `build/libs/mutations-0.3.0.jar`.

## Mutagen, the Gene Splicer and Mastery Tomes

- **Mutagen Ore** (stone and deepslate) generates about as often as gold, from the bottom of the world up to Y 32. It glows faintly. Mine it with an iron pickaxe or better; the ore drops itself. Smelt or blast it into **Mutagen Ingots**.
- **Mutagen Geodes** are rare, small geodes deep underground (Y -56 to 0): a smooth basalt and calcite shell lined with **Blocks of Mutagen Crystal**, with **Mutagen Clusters** growing inside. Breaking a cluster drops 2-4 **Mutagen Crystals**. Four crystals craft a Block of Mutagen Crystal.
- **Gene Splicer**: crafted from ingots, crystals, a diamond and a brewing stand:
  ```
  I C I
  C D C     I = Mutagen Ingot, C = Mutagen Crystal
  I B I     D = Diamond, B = Brewing Stand
  ```
  Right-click it to:
  - **Respec stats**: 2 Mutagen Crystals + 10 XP levels (instead of 30 levels from the mutation screen).
  - **Splice out a secondary**: 4 Mutagen Crystals + 20 XP levels. Removes that secondary and offers 3 new ones from your base mutation's list (never the one you removed). Pick one in the Splicer or the mutation screen.
- **Mastery Tome**: right-click to read it for enough mastery XP to gain about two levels. Found (with Mutagen Crystals) in dungeon, mineshaft, desert and jungle temple, stronghold library, ancient city and woodland mansion chests.

## Nullite and the Nullite Spear

Nullite is a green crystal that shuts mutant powers off, like kryptonite.

- **Meteor Craters** are rare: a 45-block-wide bowl with a split **Meteorite** at the bottom, glowing cracks, **Nullite Clusters** and spires of Mutagen Crystal. A drilling rig stands over it (climb the ladder for a chest), and the crew left tents, a truck and a cabin with loot. Two Failed Experiment spawners. Ops can call one down with `/mutation crater`.
- **Nullite Clusters**: mine with an iron pickaxe for 1-2 **Nullite Shards**. Like kryptonite, standing within 8 blocks of Nullite suppresses a mutant's powers.
- **Containment Rods** are found in Gene Lab chests.
- **Nullite Spear**: Nullite Shard, Nullite Shard, Containment Rod stacked vertically (shards on top). A real spear (jab and charge attacks), between iron and diamond. Repaired with Nullite Shards.
  - A **jab** suppresses the mutant you hit for **5 seconds**; a **charged hit** for **15 seconds**.
  - **Suppressed**: no active abilities, no passives, no toggled forms, no mutation looks. The HUD shows a countdown.
  - **Holding** the spear (either hand) suppresses your own powers while you hold it.

## Catalysts

Each base mutation has a Catalyst, found in the vault of that mutation's Gene Lab (see below). Hold it in either hand for its boost:

| Mutation | Catalyst | Boost |
|---|---|---|
| Regenerator | Troll Heart | Regenerate twice as fast |
| Kinetic Mind | Focus Prism | +50% telekinesis range, hold 1 extra block |
| Stormcaller | Storm Rod | Counts as rain for you, even in clear weather |
| Phaser | Kinetic Soles | Unlocks one extra speed tier |
| Cryo | Frost Core | Heat no longer weakens you |
| Blinker | Ender Lens | +50% Blink and Displace range |
| Colossus | Titan Gauntlet | Ground Pound hits 50% harder and farther |
| Siren | Resonance Crystal | Sonic Scream reaches 50% farther and stuns |
| Absorber | Capacitor Cell | Absorb charge 50% faster |
| Chameleon | Prism Cloak | Mimic lasts twice as long |
| Pyro | Ember Heart | Rain no longer hurts you (water still does) |
| Host | Symbiote Jar | The organism starves half as fast |
| Bullet | Heat Sink | Fire twice as much before you overheat |
| Fierce Wings | Gale Feather | Stronger flaps that cost no hunger |
| Shadow | Void Lantern | Stay merged in the shadows up to light level 13 |
| Radiation | Lead-Lined Core | Radiation Beam lasts 4 seconds and hits 30% harder |
| Luminary | Sunstone | Radiance never drains in the dark |
| Magnetar | Lodestone Heart | Doubles your item magnet and Polarity Pull range |
| Venom | Venom Gland | All your poisons last twice as long |
| Verdant | Heartseed | Heal twice as fast on grass, and meat feeds you again |
| Earthshaper | Geode Heart | Pillars and walls are bigger and last twice as long |
| Beastcaller | Alpha Fang | Spirit wolves last 60 seconds and hit 50% harder |
| Chrono | Broken Pocketwatch | Rewind goes back 10 seconds, and the hunger downside is gone |
| Swarm | Queen's Jelly | The swarm stings twice as often and smoke no longer scatters it |
| Graviton | Neutron Core | No more gravity flips, and you can hover for 6 seconds |
| Tidecaller | Tide Pearl | You never dry out |
| Crystalline | Flawless Gem | No shatter weakness, and reflection rises to 35% |
| Elastic | Rubber Core | +2 more reach, and no weakness to sharp weapons |
| Soulbinder | Phylactery | Store up to 20 souls, and daylight no longer burns you |
| Micro | Size Crystal | Instant size shifts, and being big costs no extra hunger |
| Tax Man | Golden Ledger | Collect twice as much Revenue, and keep half of it when you die |
| Landlord | Golden Deed | Own up to 6 chunks, and rent is doubled |
| Lore Keeper | The First Page | Hold 200 Ink, and your spells act one level higher |
| Conjurer | Spirit Mask | Command Spirits recharges twice as fast |
| Transformer | Helix Vial | Stability refills twice as fast |

## Abandoned Gene Labs

Ruined research compounds, each built to study one mutation and decorated for it.

- **Surface:** a fenced yard with a two-story ruin, shipping containers (one is open), a radio mast and a glass dome. The main stair is in the lobby; a ladder shaft goes down from the dome.
- **Basement 1:** dormitory, canteen, decontamination, security room, records library with **Research Notes**, surgery with a Gene Splicer, and generators.
- **Basement 2** (stair at the end of the corridor): the specimen hall with giant tanks and a catwalk, the reactor, and the vault.
- **Vault:** behind iron doors (press the button beside them): the lab's **Catalyst**, a Mastery Tome, Mutagen Crystals, the lab's research note and sometimes a Containment Rod.
- Five Failed Experiment spawners and eight loot chests are spread through the building.
- Ops can build one with `/mutation lab <mutation>`.

## Failed Experiments

Mutated test subjects that guard the labs. Zombie-like, but they never burn in daylight. Each carries one power:
**Burning** (sets you on fire, fire-proof), **Frozen** (slows and chills you), **Unstable** (teleports to you and blinks away when hurt), **Hulking** (40% bigger, much tougher and stronger, slower), **Leeching** (heals when it hits you). They drop rotten flesh and sometimes a Mutagen Crystal.

## Specimen Chamber

A two-block-tall glass tube of glowing Mutagen fluid with a subject floating inside, built in the Gene Splicer's style. Craft: Mutagen Ingot / Glass / Mutagen Ingot, Glass / Mutagen Crystal / Glass, Mutagen Ingot / Glass / Mutagen Ingot. Gene Labs have them in their mutation's color.

## Containment gear

- **Inhibitor Field** (block). Craft: Iron / Nullite / Iron, Nullite / Redstone Block / Nullite, Iron / Nullite / Iron. Every second it suppresses all mutant players within 16 blocks, and puts the Suppressed effect on mobs.
- **Inhibitor Collar.** Craft: Leather, Nullite Shard, Leather. Right-click a player or mob to suppress them for 60 seconds. Single use.
- **Containment Suit** (helmet, suit, leggings, boots). Mutagen Ingots plus a Nullite Shard. Each piece cuts damage from mutation abilities by 15%, so a full set blocks 60%.
- **Psi Beacon.** Craft: Eye of Ender on top, Mutagen Crystal / Glass / Mutagen Crystal, then 3 Mutagen Ingots. Right-click it to list every mutant within 64 blocks and how far away they are.

## Mutant Haven

A hidden town. Look for a mossy rock outcrop with a doorway on the surface. A winding stair leads 48 blocks down to a guarded tunnel and a huge cavern. Monsters can't spawn here.

| Resident | What they do |
|---|---|
| The Elder | Gives you jobs, one at a time (see below) |
| Quartermaster | Sells Mutagen Crystals and Ingots, Nullite Shards, Containment Rods |
| Archivist | Mastery Tomes |
| Keeper | One mutation's Catalyst (64 emeralds + 32 crystals), Specimen Chambers |
| Cartographer | Gene Lab, Meteor Crater and Containment Prison maps |
| Cook | Haven food: Glowcap Stew, Cave Loaf, Crystal Candy, Smoked Blindfish |
| Gene-Smith | One mutation weapon, Mutagen Ingots, Containment Suit pieces |
| Healer | Heals you to full and clears bad effects, free, once a minute. Otherwise sells potions |
| Beast Handler | Wolves, wolf armor, saddles, leads, name tags |
| Trainer | One lesson a day for 12 emeralds: enough mastery XP for a level |
| Haven Guards | Fight any monster that gets in |
| Mutant Kids | Play in the plaza, and share candy once a day |

**The Elder's jobs**, in order: bring 12 Mutagen Crystals; defeat 5 Failed Experiments; bring 16 bread; bring 3 Nullite Shards; bring a written book from a lab; defeat the Warden-Director (reward: **your own mutation's Catalyst**); defeat Subject Zero. Click the Elder to get a job, check on it, and hand it in. After all seven, the first five repeat.

Haven food is just food. It has no powers. Ops can build a Haven with `/mutation haven`; stand where you want the entrance.

## Containment Prison

A rare prison built to hold mutants, with two separate boss fights.

1. **The fortress.** Four searchlight towers with ladders, a gatehouse, a yard and a central keep. The keep has an armory, barracks upstairs and a control room at the very top. A stair in the middle of the ground floor leads down.
2. **The panopticon.** Three rings of cells around a guard tower, joined by ladders. Some cells are open, with loot or Failed Experiment spawners. The **Inhibitor Field** on the tower roof switches your powers off here. There's a door and a ladder inside the tower.
3. **Director's office**, through a tunnel on one side. This is where you fight the **Warden-Director** (220 HP). He wears a full Containment Suit and swings a **Shock Baton** about every 2 seconds; each hit jolts you with a moment of Slowness. Every 12 seconds or so he lunges at you from range, and he releases 2 Failed Experiments at 66% and again at 33% health.
   - **Drops:** the **Director's Keycard**, his **Shock Baton** (an iron-tier club that slows what it hits), the **Overseer's Spear** (a stronger spear whose suppression lasts twice as long), Nullite and a Mastery Tome.
4. **The deep cell**, on the opposite side, behind a sealed **Containment Gate**. Right-click it with the Keycard to open it. Inside is **Subject Zero** (300 HP), who switches power every 8 seconds and uses it every 3–6 seconds:
   - **Pyro:** shoots two fireballs.
   - **Cryo:** fires a freezing line that slows you.
   - **Stormcaller:** calls lightning.
   - **Blinker:** teleports behind you.
   - **Colossus:** gains armor and ground-pounds.
   
   Hit it with Nullite (a Nullite or Overseer's Spear, or an Inhibitor Collar) to lock it in place. While suppressed it can't switch forms and takes 25% more damage.
   - **Drops:** the **Heart of Zero** (use it to permanently gain **one extra secondary mutation slot**; works once per player), 3 Mastery Tomes, Nullite and Mutagen.

Chests in the office and the deep cell hold plenty of Nullite, Mastery Tomes, Inhibitor Collars and Containment Suit pieces. Ops can build a prison with `/mutation prison`. Containment Gates can't be broken.

## Places to find

| Place | Where | What to do there |
|---|---|---|
| Crashed Transport | Common | Early loot, and a flight log: a map to a Gene Lab |
| Hunter Outpost | Land | Inhibitor Fields switch your powers off inside the walls. Break all four, press the buttons to open the cages and talk to the mutants inside, and beat the Hunter Captain in the hall |
| Quarantined Town | Land | Clear out the Failed Experiments, then talk to the four survivors |
| Black Market | Under an ordinary-looking well | Right-click the metal plate in the well to ride the lift down. Eight dealers, a fighting pit, and a vault that needs a Director's Keycard |
| Mutant Arena | Land | Ring the gong for ten waves. Ring it again at any time to leave with your winnings. Die, and you get nothing. Wave 10 is the Arena Champion |
| Temple of the First Mutant | Land | Touch the four altars and beat three waves of Sentinels at each. Then take the relic from the shrine on top |
| Sunken Lab | Deep ocean | Swim in through the glowing tunnel under the small dome. The Leviathan circles outside |
| Sky Station | High in the sky, rare | Fly up, or find the small lit pad on the ground below it and ride the lift. The best loot in the mod |

- **The pit** has five waves. Clear them all and you win a Director's Keycard, which opens the vault.
- After a win the arena and the pit rest for 5 minutes (2 minutes if you left early).
- Haven Cartographers sell a **Map to Somewhere Strange** that leads to one of these.
- None of them appear close to a village.

## Omega Awakening

At **mastery level 75** your base mutation reaches its full potential and unlocks an **ultimate** on its own key (**Z**, rebindable). Each ultimate has a **10-minute cooldown**, which the Mutation stat shortens like any other. While one is running, your eyes blaze and an aura swirls around you in your mutation's color.

| Mutation | Ultimate | What it does |
|---|---|---|
| Regenerator | **Undying** | For 30s you can't drop below half a heart. When it ends you heal to full. |
| Kinetic Mind | **Gravity Well** | Rips up to 24 blocks out of the ground around you, spins them in orbit for 3s while dragging nearby mobs in, then hurls them all where you look. |
| Stormcaller | **Eye of the Storm** | For 20s you fly with full storm power in any weather, and lightning strikes up to 2 enemies near you every second. |
| Phaser | **Time Blur** | For 15s you move and attack far faster than your top speed; mobs within 24 blocks crawl and incoming projectiles slow down. |
| Cryo | **Absolute Zero** | Hits and freezes everything within 20 blocks and cages mobs in ice. The ground (and trees) turn to snow and ice for a minute before thawing back, water turns to ice and lava to obsidian. A blizzard keeps them frozen for 10s. |
| Blinker | **Fracture** | Chain-blinks to up to 8 enemies in sight, striking each one, in about a second. |
| Colossus | **Titan** | For 30s you grow to double size in Steel Form, with more damage and reach; your footsteps shake the ground and hurt mobs. |
| Siren | **Banshee Wail** | A scream in every direction: heavy damage within 14 blocks, mobs are stunned for 5s, and glass shatters. |
| Absorber | **Overload** | Releases all your stored charge in one blast (bigger and stronger the more charge), then for 10s you absorb 100% of damage as charge. |
| Chameleon | **Doppelganger** | Three decoys wearing your skin wander off and draw the mobs, while you go fully invisible (armor too) for 20s. |
| Pyro | **Supernova** | You explode in a ring of fire on the ground where you stand, then launch up and fly as living flame for 15s. |
| Bullet | **Bullet Storm** | 6 seconds of full-auto fire with your selected ammo. It uses no ammo and builds no heat. |
| Fierce Wings | **Skyfall** | You soar up and hover, raining razor feathers on the mobs below for about 8 seconds. |
| Host | **Consume** | Tendrils seize up to 5 nearby mobs, drag them in and devour them; you heal 2 hearts and get food for each, and the organism is fed. |

Bosses can't be stunned by Banshee Wail or seized by Consume.

## Mutation Weapons

Every mutation has its own weapon, a bit stronger than iron and weaker than diamond. **Only that mutation can hold it.** If anyone else tries, it's pushed out of their hand into their inventory (or dropped if it's full). The special powers switch off while you're suppressed. Repair them with Mutagen Ingots.

Every recipe uses Mutagen Ingots (M), Mutagen Crystals (C), sticks (S) and one themed ingredient (X):

| Mutation | Weapon | Power | Themed ingredient |
|---|---|---|---|
| Regenerator | **Bloodthorn Blade** | Hits heal you (15% of the damage, 35% when you're below 40% health). | Golden Apple |
| Kinetic Mind | **Orbit Chakram** | Right-click to throw it. It steers toward where you're looking, cuts through up to 3 mobs, then flies back to your hand. | Ender Pearl |
| Stormcaller | **Thunderhead Maul** | Hits call lightning on the target (once every 2s) and do 25% more damage in the rain. | Lightning Rod |
| Phaser | **Blur Daggers** | Attack 12% faster for every speed tier. | Sugar |
| Cryo | **Glacier Halberd** | +1.5 reach. Hits slow and frost mobs. Right-click raises a line of ice spikes that hurts, freezes and pops up mobs (4s cooldown). | Blue Ice |
| Blinker | **Rift Knife** | Right-click to throw it. You teleport to wherever it lands and it returns to your hand (2s cooldown). | Eye of Ender |
| Colossus | **Earthbreaker** | In Steel Form, each hit sends out a shockwave that hits mobs around the target for half damage. | Block of Iron |
| Siren | **Echo Bow** | Arrows burst in a sonic boom where they land, hurting and dazing everything within 3.5 blocks. | Amethyst Shard |
| Absorber | **Capacitor Blade** | Hits store 1 charge. Right-click spends 10 charge on a 24-block energy slash. | Block of Redstone |
| Chameleon | **Shade Fang** | Deals 2.5x damage from behind, or while you're hidden or invisible. | Ink Sac |
| Pyro | **Ember Scythe** | Hits set mobs on fire. Right-click sweeps an arc of flame in front of you (3s cooldown). | Blaze Rod |
| Bullet | **Gunblade** | Right-click fires a round of your selected ammo that builds no heat (1s cooldown). | Crossbow |
| Fierce Wings | **Talon Glaive** | Hits deal 50% more while you're in the air. Right-click does a wing-powered dash forward (2s cooldown). | Hawk Feather |
| Host | **Symbiote Whip** | +2.5 reach. Hits yank mobs toward you and push the organism's hunger back by 30s. | Fermented Spider Eye |
| Shadow | **Duskblade** | Hits blind the target for 2s and deal 40% more damage at light level 7 or lower. | Black Dye |
| Radiation | **Isotope Cleaver** | Every hit adds 2 Radiation Sickness stacks. | Glowstone Dust |
| Luminary | **Dawn Saber** | Sets undead on fire and deals 50% more damage to them. | Glowstone |
| Magnetar | **Lodestone Flail** | Right-click hooks the mob you're looking at and yanks it to you (3s cooldown). | Lodestone |
| Venom | **Viper Kukri** | Each hit on the same mob raises its poison by one level, up to Poison IV. | Spider Eye |
| Verdant | **Thornbranch Staff** | Hits entangle the target (Slowness III, 2s). Right-click bonemeals a 5x5 area (10s cooldown). | Oak Sapling |
| Earthshaper | **Quarry Maul** | Mines like a pickaxe. Hits send a tremor that hurts mobs behind the target. | Iron Pickaxe |
| Beastcaller | **Packleader's Spear** | Hits mark the target for 10s; your animals and spirit wolves go after marked mobs. | Bone |
| Chrono | **Hourglass Blade** | Hits slow the target (Slowness II, 2s). Right-click rewinds your last 3 seconds (20s cooldown). | Clock |
| Swarm | **Stinger Rapier** | Fast hits that poison, and each hit leaves an insect stinging the target for 3s. | Honeycomb |
| Graviton | **Event Horizon** | Hits pin the target to the ground (Slowness III, 2s). | Obsidian |
| Tidecaller | **Coral Trident** | Right-click throws it and it always comes back. Twice as strong in water or rain. | Prismarine Shard |
| Crystalline | **Geode Blade** | Hits have a 25% chance to burst into shards that hit nearby mobs. | Amethyst Block |
| Elastic | **Recoil Hammer** | Hits knock mobs twice as far and bounce you up a little. | Slime Ball |
| Soulbinder | **Reaper's Sickle** | Kills with it give 2 souls instead of 1. | Soul Sand |
| Micro | **Scale Hammer** | Grows with you: quicker but weaker while tiny, crushing while big. | Iron Block |
| Tax Man | **Gavel of Collections** | Hits sometimes knock gold nuggets out of the target. Right-click: 10 Revenue for a slam that stuns mobs around you (5s cooldown). | Gold Block |
| Landlord | **Master Key** | Hits deal 50% more on your Property. Right-click: your next hit evicts the mob (5s cooldown). | Tripwire Hook |
| Lore Keeper | **Spellquill** | Hits give back 5 Ink. Right-click the ground: write your open spell as a rune that goes off when a mob steps on it. | Feather |
| Conjurer | **Calling Bell** | Hits mark the target for 6 seconds: your spirits go after it and deal 25% more damage to it. | Gold Ingot |
| Transformer | **Gene Claw** | Keeps working while you're transformed. Hits give back a little Stability. | Bone |

## Bullet

Your body turns ore into ammunition. **Fire** (R by default) shoots a round of your selected ammo from your inventory, **Switch Ammo** cycles to the next kind you're carrying, and **Scattershot** fires a 5-pellet shotgun blast for one ammo. If you run out of your selected ammo, Fire switches to the next kind you have. The HUD shows your ammo and heat.

| Ammo | Round |
|---|---|
| Iron nugget | Standard round (6 damage) |
| Coal | Incendiary: sets the target on fire |
| Copper ingot | Shock: arcs to the nearest other mob for 70% damage |
| Gold nugget | Very fast, bounces off a wall once |
| Redstone | Blast: explodes on impact, hurting everything within 3 blocks (no block damage) |
| Lapis lazuli | Heavy: big knockback and Slowness II |
| Diamond | Piercing: goes through up to 4 mobs (10 damage) |
| Netherite scrap | 16 damage that ignores armor |

**Heat:** each shot adds 12 heat and a Scattershot adds 35. Heat cools by 1 every tick. At 100 you **overheat**: you catch fire, take a little damage, and can't shoot for 5 seconds.

## Fierce Wings

Permanent hawk wings, folded on your back on the ground and spread while you glide.
- **Glide:** jump while you're in the air to spread your wings and glide like an elytra.
- **Flap:** press jump while gliding for a burst of lift and speed. Each flap costs a little hunger.
- **No fall damage**, ever.
- **Downsides:** chestplates (and elytra) won't fit over your wings, and fire hurts you 50% more.

**Actives:**
- **Feather Volley:** throws a fan of 5 razor feathers.
- **Wing Gust:** blasts mobs back and turns projectiles around.
- **Dive Strike:** used in the air, it plunges you down. The landing hits everything around you harder the farther you fell.

The Hawk Feather (2 from a Feather plus Brown Dye) is used to craft the Talon Glaive.

## The v0.19 mutations

Eighteen new base mutations. Each has 3 actives, an Omega ultimate, 8 secondaries (2 of them actives), a weapon, a Catalyst and its own Gene Lab theme. The full list of abilities is in **DESIGN.md**. A few things worth knowing:

- **Meters on the HUD:** Luminary's *Radiance*, Soulbinder's *Souls*, Tax Man's *Revenue*, Micro's size, and Landlord's *Property*.
- **Shadow** merges into darkness (light 7 or lower) and is pulled out by bright light. Merged, you can't attack or break blocks.
- **Soulbinder** burns in daylight without a helmet and heals at half rate. Raised undead and summoned animals are your *minions*: they follow you, fight what you fight, never hurt players, and vanish after a while or when you leave.
- **Micro** cycles normal, tiny and big with Size Shift. Tiny: dodge 20% of hits, no fall damage, weak hits. Big: more health, reach and damage, slower and hungrier.
- **Tax Man** earns Revenue from kills and spends it on Garnish and Bribe. Iron golems hate you and villagers charge more.
- **Landlord** claims up to 3 Overworld chunks with Stake Claim. On your Property you're strong, trespassers glow, and every 10 minutes you collect rent (emeralds per villager, gold nuggets per animal). Far from it you're homesick.
- **Chrono's** Time Stop freezes every mob within 32 blocks for 5 seconds. Damage dealt to frozen mobs lands all at once when time restarts.

## Lore Keeper

You start with Protection, Flame and Efficiency, all at level I.

- **Learn spells:** hold a plain book and use **Inscribe** (5 levels) for a random enchanted book, or **sneak + right-click** any enchanted book to study it. Studying uses the book up. Spells are kept for good.
- **Choose a spell:** tap **Turn the Page** for the next one (sneak for the last one), or **hold** it to open the Grimoire.
- **Cast it:** aim at a mob or player, aim at a block to change the world, or sneak to cast on yourself.
- **Ink:** spells cost 10 to 40. It refills by 1 a second, and faster from XP. Higher levels are stronger and cost more.
- Attack spells leave your pets alone, and only hurt players where PvP is on. Ice, water, walls and vanished blocks go back to normal; tunnels, harvests and holes are permanent.
- Enchantments from other mods work too: casting one lends it to the item you or your target is holding for a minute.

## Conjurer

| Spirit | Mastery level | In a fight | Big move (Command Spirits) |
|---|---|---|---|
| Emberfox | 1 | Quick, sets enemies alight | Fire dash (never burns blocks) |
| Stonehorn | 1 | Tough, draws attacks to itself | Ram charge |
| Gale Owl | 5 | Flies | Gust, and Slow Falling for you |
| Mist Serpent | 10 | Slows enemies | Holds an enemy still (bosses are slowed) |
| Lantern Stag | 20 | Doesn't fight, heals you | Heals 4 hearts and clears bad effects |
| Thornback Bear | 30 | Heavy hits, hurts attackers | Ground slam |

- Tap **Choose Spirit** for the next one, or **hold** it to see them all. **Conjure** calls your chosen spirit, or sends it home.
- Two can be out at once. Calling a third sends the oldest home.
- Spirits never hurt you, other players or pets.

## Transformer

| Form | What it's good at | Form Power |
|---|---|---|
| Wolf | Fast, smells enemies nearby | Pounce |
| Spider | Climbs walls, sees in the dark | Web an enemy |
| Creeper | Explodes without hurting itself | Blast (doesn't hurt you or blocks) |
| Phantom | Flies, but has little health | Dive |
| Guardian | Breathes water, hurts attackers | Laser that ignores armor |
| Iron Golem | Huge, strong, slow | Hurl an enemy into the air |
| Blaze | Fireproof, hovers while you hold jump, hurt by water | Three fireballs |
| Enderman | Long reach, hurt by water | Teleport |

- **Learning:** defeat 3 of a creature. For friendly ones, sneak + right-click with an empty hand instead: it doesn't hurt them.
- **Stability** lasts about a minute in a form and refills in about 40 seconds as a human.
- Armor still protects you while transformed, but it's hidden. Weapons and tools don't work, except the **Gene Claw**.
- **Hybrid:** transform, choose a second form, then use it. Form Power fires both powers for 20 seconds.

