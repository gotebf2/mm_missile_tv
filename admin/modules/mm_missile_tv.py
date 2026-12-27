# vim: ts=4 sw=4 noexpandtab
"""TV missile macro detector: autoclick and repeated curves.

AUTOCLICK (Controls.con, c_GIOk ... 0.0334): every click gives the missile a
new target. With the macro the clicks land on every other server tick, so the
gaps between corrections become exact multiples of 2 ticks. By hand they are
irregular.

With other intervals in Controls.con the clicks come in blocks: many
gaps of 2 ticks in a row, then many of 3. The repeated short gaps are counted
too. By hand they almost never repeat.

FIXED CLOCK (external clicker programs): these click slower than the macro
and not in step with the server, but always at the same pace, flight after
flight. A person may click as fast, but the pace changes from one flight to
the next. By default this check only logs (clockAction).

REPEATED CURVES:
Records the path of each TV missile on the server, turns the curves into a
list of events (when it started / stopped turning, which way and how many
degrees) and compares it with earlier flights of the SAME player. A person
repeats the shape of the maneuver, but not the timing; a macro repeats both.

By default the module ONLY LOGS. Chat warnings and kick are optional (action).

===== Install =====
 Copy to admin/modules/ and add to modmanager.con:
 modmanager.loadModule "mm_missile_tv"

===== Config (only integers and quoted strings) =====
 # Projectiles to watch. If you use addTemplate, list ALL the ones you want.
 mm_missile_tv.addTemplate "agm114_hellfire_tv"
 # Minimum turn speed to count as a curve (degrees/s)
 mm_missile_tv.turnRate 12
 # Maximum time difference between "equal" curves (ms)
 mm_missile_tv.timeToleranceMs 35
 # Maximum angle difference between "equal" curves (%)
 mm_missile_tv.angleTolerancePct 20
 # Minimum number of matching curve events between two flights
 mm_missile_tv.minEvents 8
 # How many earlier flights must match to flag a flight
 mm_missile_tv.minRepeats 3
 # Flagged flights, among the stored ones, needed to ALERT about a player
 # (a single flagged flight happens to very regular players: it is not proof)
 mm_missile_tv.alertFlights 3
 # Autoclick: consecutive even gaps needed to flag the flight; 0 disables
 mm_missile_tv.autoclickRun 8
 # ...and how many of them must be exactly 2 ticks
 mm_missile_tv.autoclickTwos 4
 # Other intervals: repeated short gaps (2-2 or 3-3 in a row) needed to flag
 # the flight, at least 3 of them 2-2; 0 disables
 mm_missile_tv.autoRepeats 8
 # Fixed clock: flights with enough clicks needed to judge; 0 disables
 # (must not be larger than historySize)
 mm_missile_tv.clockFlights 6
 # ...and how closely they must follow the same pace (0-100)
 mm_missile_tv.clockScore 50
 # What to do on a FIXED CLOCK alert: 0 = only log, 1 = warn, 2 = warn and
 # kick. Never does more than "action" allows
 mm_missile_tv.clockAction 0
 # What to do on an AUTOCLICK alert (repeated curves are only logged):
 # 0 = only log, 1 = only warn in chat, 2 = warn and kick
 mm_missile_tv.action 0
 # Which warning kicks (3 = warns 1/3, warns 2/3, kicks on 3/3)
 mm_missile_tv.kickAtWarning 3
 # NEW flagged flights for each warning after the first one
 # (the first warning needs alertFlights)
 mm_missile_tv.nextFlights 2
 # A flight with at least this many 2-tick gaps counts twice; 0 disables
 mm_missile_tv.strongTwos 10
 # ...or with this many repeated short gaps; 0 disables
 mm_missile_tv.strongRepeats 12
 # 1 = everyone sees the warnings, 0 = only the player (kick is always public)
 mm_missile_tv.publicWarnings 1
 # Seconds between the message and the kick
 mm_missile_tv.kickDelay 5
 # 1 = also allow warnings and kick on a ranked server
 mm_missile_tv.allowRanked 0
 # Players with this mm_admin_core level or higher are never warned or kicked,
 # only logged: 0 = nobody is exempt (mm_admin_core not needed),
 # 1 = VIPs and admins, 2 = only admins. If the level cannot be read, the
 # player is not punished either
 mm_missile_tv.exemptLevel 0
 # Flights stored per player
 mm_missile_tv.historySize 10
 # Maximum distance from the gunner at launch (m)
 mm_missile_tv.ownerDistance 40
 # 1 = only consider players who are not in the main (pilot) seat
 mm_missile_tv.gunnerOnly 1
 # CSV files; "" disables
 mm_missile_tv.logFile "mm_missile_tv5.csv"
 mm_missile_tv.trackFile ""

===== Rcon =====
 missiletv status            module state
 missiletv report            summary per player
 missiletv player <name>     latest flights of a player
 missiletv templates         projectiles in the air now (find names in mods)
 missiletv reset             clears the history

===== History =====
 v2.4 - 27/12/2026: detects other Controls.con intervals by repeated
 short gaps. New CSV: mm_missile_tv5.csv

 v2.3 - 25/12/2026: optional exemption by mm_admin_core level (exemptLevel).
 Exempt players are still logged

 v2.2 - 23/12/2026: optional warnings and kick for the fixed clock check
 (clockAction, off by default). Only counts flights that follow the pace
 themselves, so a player who closes the program stops being warned

 v2.1 - 23/12/2026: fixed clock check for external clicker programs, only
 logged. New CSV: mm_missile_tv4.csv

 v2.0 - 22/12/2026: whole module translated to English. Detection unchanged

 v1.9 - 22/12/2026: kick message in the mm_admin_core "Punished" format

 v1.8 - 22/12/2026: messages in the mm_vehicle_kit_enforcer format: private
 WARNING and a public line with the module name

 v1.7 - 22/12/2026: a flight with a very strong signal counts twice (during
 calibration, normal clicking reached at most 4 gaps of 2 ticks)

 v1.6 - 22/12/2026: private instruction in a single line

 v1.5 - 22/12/2026: short messages. The game chat shows about 5 lines of 65
 letters and the main warning was scrolling away

 v1.4 - 22/12/2026: numbered warnings for everyone (1/3, 2/3) and kick on the
 third. The player is told privately how to fix it. Only acts on a ranked
 server with allowRanked 1

 v1.3 - 22/12/2026: optional chat warning and kick for autoclick, off by
 default and blocked on ranked servers

 v1.2 - 22/12/2026: detects autoclick by the gap between corrections. Removes
 the "high rate" check from v1.1, which pointed at players WITHOUT a macro.
 New CSV: mm_missile_tv3.csv

 v1.1 - 22/12/2026: measures the correction rate (curves per second).
 New CSV: mm_missile_tv2.csv

 v1.0 - 22/12/2026: first version
"""

import math

import bf2
import host
import mm_utils

__version__ = 2.4

__required_modules__ = {
	'modmanager': 1.0
}

__supports_reload__ = True

__supported_games__ = {
	'bf2': True,
	'bf2142': False,
	'bfheroes': False,
	'bfp4f': False
}

__description__ = "TV missile macro detector v%s" % __version__

configDefaults = {
	'templates': [ 'agm114_hellfire_tv' ],
	'turnRate': 12,
	'timeToleranceMs': 35,
	'angleTolerancePct': 20,
	'minEvents': 8,
	'minRepeats': 3,
	'alertFlights': 3,
	'autoclickRun': 8,
	'autoclickTwos': 4,
	'autoRepeats': 8,
	'clockFlights': 6,
	'clockScore': 50,
	'clockAction': 0,
	'action': 0,
	'kickAtWarning': 3,
	'nextFlights': 2,
	'strongTwos': 10,
	'strongRepeats': 12,
	'publicWarnings': 1,
	'kickDelay': 5,
	'allowRanked': 0,
	'exemptLevel': 0,
	'historySize': 10,
	'ownerDistance': 40,
	'gunnerOnly': 1,
	'logFile': 'mm_missile_tv5.csv',
	'trackFile': ''
}

# same format as mm_vehicle_kit_enforcer
COLOR = "\xa7C1001"
# up to 60 letters per line, otherwise the chat wraps
WARN_TEXT = "Close BF2 and remove your macro"
WARN_CLOCK = "Close your clicker program"

PROJECTILE_CLASS = 'dice.hfe.world.ObjectTemplate.GenericProjectile'
SCAN_INTERVAL = 0.1		# look for new missiles (s)
STALE_TIME = 0.5		# not moving for this long = flight ended (s)
MAX_FLIGHT_TIME = 60.0	# safety limit (s)
MIN_SAMPLES = 15
MAX_EVENTS = 30			# limits the cost of the comparison
MAX_PLAYERS = 200
IGNITION_TICKS = 9		# the start of the flight is automatic, not player controlled
PULSE_ON = 0.15			# degrees per tick: started correcting
PULSE_OFF = 0.1			# degrees per tick: was still
REPEAT_TWOS = 3			# of the repeated gaps, how many must be 2-2 (about 15 clicks/s)
CLOCK_MIN = 2.2			# paces tested by the fixed clock check (ticks per click)
CLOCK_STEP = 0.02
CLOCK_COUNT = 86		# up to 3.9 ticks
CLOCK_OWN = 0.45		# a single flight follows the common pace
CLOCK_CLICKS = 12		# flights with fewer clicks are not judged

#
# Analysis (does not depend on the game)
#

def distance( a, b ):
	return math.sqrt( ( a[0] - b[0] ) ** 2 + ( a[1] - b[1] ) ** 2 + ( a[2] - b[2] ) ** 2 )

def turn_rates( samples ):
	"""[(t, x, y, z)] -> [(t, dt, yaw deg/s, pitch deg/s)]"""
	heads = []
	last_yaw = None
	for i in range( 1, len( samples ) ):
		a = samples[i - 1]
		b = samples[i]
		dx = b[1] - a[1]
		dy = b[2] - a[2]
		dz = b[3] - a[3]
		flat = math.sqrt( dx * dx + dz * dz )
		if flat + abs( dy ) < 0.01:
			continue
		yaw = math.degrees( math.atan2( dx, dz ) )
		pitch = math.degrees( math.atan2( dy, flat ) )
		if last_yaw is not None:
			# avoid the jump between 180 and -180
			while yaw - last_yaw > 180.0:
				yaw -= 360.0
			while yaw - last_yaw < -180.0:
				yaw += 360.0
		last_yaw = yaw
		heads.append( ( ( a[0] + b[0] ) / 2.0, yaw, pitch ) )

	rates = []
	for i in range( 1, len( heads ) - 1 ):
		a = heads[i - 1]
		b = heads[i + 1]
		dt = b[0] - a[0]
		if dt <= 0:
			continue
		# cos(pitch): in a vertical dive the yaw is meaningless
		yaw_rate = ( b[1] - a[1] ) / dt * math.cos( math.radians( heads[i][2] ) )
		rates.append( ( heads[i][0], dt / 2.0, yaw_rate, ( b[2] - a[2] ) / dt ) )
	return rates

def find_events( rates, threshold ):
	"""Curve events: [(t, axis, state, degrees)], axis 0=yaw 1=pitch, state -1/0/1.
	degrees is how much the missile turned until the next event on the same axis.
	"""
	events = []
	for axis in ( 0, 1 ):
		segs = [ [ None, 0, 0.0, 0 ] ]
		for r in rates:
			value = r[2 + axis]
			state = segs[-1][1]
			# hysteresis: to leave the curve it must drop to 60% of the limit
			if value > threshold:
				state = 1
			elif value < -threshold:
				state = -1
			elif abs( value ) < threshold * 0.6 or value * state < 0:
				state = 0
			if state != segs[-1][1]:
				segs.append( [ r[0], state, 0.0, 0 ] )
			segs[-1][2] += value * r[1]
			segs[-1][3] += 1
		# drop single-sample wobbles and join equal segments
		clean = segs[:1]
		for s in segs[1:]:
			if s[3] < 2:
				continue
			if s[1] == clean[-1][1]:
				clean[-1][2] += s[2]
			else:
				clean.append( s )
		for s in clean[1:]:
			events.append( ( s[0], axis, s[1], s[2] ) )
	events.sort()
	return events

def pulse_ticks( samples ):
	"""Ticks where a correction started from a still axis (= new click).
	Counts positions instead of using the clock, which varies from 28 to 56 ms.
	Returns a list of parts; a lost tick starts another part.
	"""
	steps = []
	for i in range( 1, len( samples ) ):
		steps.append( distance( samples[i][1:], samples[i - 1][1:] ) )
	parts = [ [] ]
	last_head = None
	last_turn = None
	for i in range( len( steps ) ):
		a = samples[i]
		b = samples[i + 1]
		dx = b[1] - a[1]
		dz = b[3] - a[3]
		head = ( math.degrees( math.atan2( dx, dz ) ),
			math.degrees( math.atan2( b[2] - a[2], math.sqrt( dx * dx + dz * dz ) ) ) )
		if i > 0 and i >= IGNITION_TICKS and steps[i] > 1.5 * steps[i - 1]:
			# the server skipped a tick
			parts.append( [] )
			last_head = None
			last_turn = None
		turn = None
		if last_head is not None:
			yaw = head[0] - last_head[0]
			if yaw > 180.0:
				yaw -= 360.0
			elif yaw < -180.0:
				yaw += 360.0
			turn = ( abs( yaw ), abs( head[1] - last_head[1] ) )
			if last_turn is not None and i > IGNITION_TICKS:
				for axis in ( 0, 1 ):
					if turn[axis] > PULSE_ON and last_turn[axis] < PULSE_OFF:
						parts[-1].append( i )
						break
		last_head = head
		last_turn = turn
	return parts

def autoclick_run( parts ):
	"""Longest run of even gaps: (length, how many are exactly 2)."""
	best = ( 0, 0 )
	for ticks in parts:
		run = 0
		twos = 0
		for i in range( 1, len( ticks ) ):
			gap = ticks[i] - ticks[i - 1]
			if gap % 2 == 0:
				run += 1
				if gap == 2:
					twos += 1
				best = max( best, ( run, twos ) )
			else:
				run = 0
				twos = 0
	return best

def repeated_gaps( ticks ):
	"""Short gaps equal to the one before: (2-2 pairs, 3-3 pairs)."""
	twos = 0
	threes = 0
	for i in range( 2, len( ticks ) ):
		gap = ticks[i] - ticks[i - 1]
		if gap == ticks[i - 1] - ticks[i - 2]:
			if gap == 2:
				twos += 1
			elif gap == 3:
				threes += 1
	return ( twos, threes )

def clock_profile( ticks ):
	"""How closely the clicks follow each tested pace: list of 0.0 to 1.0.
	Returns None when there are not enough clicks.
	"""
	n = len( ticks )
	if n < CLOCK_CLICKS:
		return None
	profile = []
	for i in range( CLOCK_COUNT ):
		turn = 2.0 * math.pi / ( CLOCK_MIN + CLOCK_STEP * i )
		c = 0.0
		s = 0.0
		for t in ticks:
			c += math.cos( t * turn )
			s += math.sin( t * turn )
		profile.append( math.sqrt( c * c + s * s ) / n )
	return profile

def common_clock( profiles ):
	"""Best single pace for all flights together: (score, ticks per click)."""
	best = ( 0.0, 0.0 )
	for i in range( CLOCK_COUNT ):
		total = 0.0
		for p in profiles:
			total += p[i]
		best = max( best, ( total / len( profiles ), CLOCK_MIN + CLOCK_STEP * i ) )
	return best

def match_events( ev_a, ev_b, time_tol, angle_tol, min_events ):
	"""Finds the alignment where most curves match.
	Returns (matches, average error in s) or None.
	"""
	best = None
	if len( ev_a ) < min_events or len( ev_b ) < min_events:
		return None
	for a0 in ev_a:
		for b0 in ev_b:
			if a0[1] != b0[1] or a0[2] != b0[2]:
				continue
			shift = a0[0] - b0[0]
			used = {}
			pairs = []
			for i in range( len( ev_a ) ):
				a = ev_a[i]
				pick = -1
				pick_err = time_tol
				for j in range( len( ev_b ) ):
					b = ev_b[j]
					diff = b[0] + shift - a[0]
					if diff > time_tol:
						break
					if a[1] == b[1] and a[2] == b[2] and j not in used and abs( diff ) <= pick_err:
						pick = j
						pick_err = abs( diff )
				if pick >= 0:
					used[pick] = 1
					pairs.append( ( i, pick, pick_err ) )
			n = len( pairs )
			if n < min_events:
				continue
			# inside the matching section almost everything must match
			span = max( pairs[-1][0] - pairs[0][0], pairs[-1][1] - pairs[0][1] ) + 1
			if n < 0.85 * span:
				continue
			# the angles must match too (the last section is cut by the impact)
			good = 0
			total = 0
			for ( i, j, err ) in pairs[:-2]:
				if ev_a[i][2] == 0:
					continue
				total += 1
				diff = abs( ev_a[i][3] - ev_b[j][3] )
				if diff <= 1.5 or diff <= angle_tol * max( abs( ev_a[i][3] ), abs( ev_b[j][3] ) ):
					good += 1
			if total < 2 or good < 0.8 * total:
				continue
			err_sum = 0.0
			for p in pairs:
				err_sum += p[2]
			result = ( n, err_sum / n )
			if best is None or n > best[0] or ( n == best[0] and result[1] < best[1] ):
				best = result
	return best

#
# State
#

class Flight:
	"""One TV missile, from launch to impact."""
	def __init__( self, obj, template, now, pos ):
		self.obj = obj
		self.template = template
		self.start = now
		self.moved = now
		self.samples = [ ( now, pos[0], pos[1], pos[2] ) ]
		self.key = None
		self.name = '?'
		self.ping = 0
		self.vehicle = '?'
		self.map = '?'
		self.events = []
		self.turns = 0
		self.auto = ( 0, 0 )
		self.repeats = ( 0, 0 )
		self.clicks = []
		self.tick = 0.0			# server tick (s)
		self.clock = None
		self.clockDone = 0
		self.matches = []

	def lastPos( self ):
		return self.samples[-1][1:]

class PlayerRecord:
	def __init__( self, name ):
		self.name = name
		self.total = 0
		self.flagged = 0
		self.warned = 0
		self.kicked = 0
		self.noLevel = 0		# already reported that the level cannot be read
		self.since = 0			# only flights after this count for warning / kick
		self.clockSince = 0		# same, for the fixed clock check
		self.last = 0
		self.flights = []

class MissileTV( object ):

	def __init__( self, modManager ):
		self.mm = modManager
		self.__state = 0
		self.__config = {}
		self.__action = 0
		self.__clear()
		self.__cmds = {
			'status': { 'method': self.cmdStatus, 'level': 10 },
			'report': { 'method': self.cmdReport, 'level': 10 },
			'player': { 'method': self.cmdPlayer, 'args': '<name>', 'level': 10 },
			'templates': { 'method': self.cmdTemplates, 'level': 10 },
			'reset': { 'method': self.cmdReset, 'level': 10 }
		}

	def __clear( self ):
		self.__active = []
		self.__players = {}
		self.__pending = []		# [flight, earlier flights not compared yet]
		self.__nextScan = 0
		self.__kicks = []
		self.__unattributed = 0
		self.__errors = 0

	#
	# Rcon
	#

	def cmdExec( self, ctx, cmd ):
		"""TV missile macro detector."""
		return mm_utils.exec_subcmd( self.mm, self.__cmds, ctx, cmd )

	def cmdStatus( self, ctx, cmd ):
		"""Shows the module state."""
		total = 0
		for rec in self.__players.values():
			total += rec.total
		ctx.write( "action: %d, exempt level: %d, flights analysed: %d, in the air: %d, no owner: %d, players: %d, errors: %d\n" % (
			self.__action, self.__config['exemptLevel'], total, len( self.__active ), self.__unattributed, len( self.__players ), self.__errors ) )
		return 1

	def cmdReport( self, ctx, cmd ):
		"""Summary per player, most suspicious first."""
		rows = []
		for rec in self.__players.values():
			rows.append( ( self.__recentAuto( rec ), self.__recent( rec ), rec.name, self.__summary( rec ) ) )
		rows.sort()
		rows.reverse()
		if not rows:
			ctx.write( "no flights recorded\n" )
		for row in rows[:30]:
			ctx.write( row[3] + "\n" )
		return 1

	def cmdPlayer( self, ctx, cmd ):
		"""Latest flights of a player."""
		want = cmd.strip( '"\' ' ).lower()
		if not want:
			ctx.write( "usage: missiletv player <name>\n" )
			return 0
		found = 0
		for rec in self.__players.values():
			if rec.name.lower().find( want ) < 0:
				continue
			found = 1
			ctx.write( self.__summary( rec ) + "\n" )
			for f in rec.flights:
				ctx.write( "  %s\n" % self.__describe( f ) )
		if not found:
			ctx.write( "no flights from '%s'\n" % want )
		return found

	def cmdTemplates( self, ctx, cmd ):
		"""Lists the projectiles in the air right now."""
		names = {}
		for obj in bf2.objectManager.getObjectsOfType( PROJECTILE_CLASS ):
			names[obj.templateName] = names.get( obj.templateName, 0 ) + 1
		if not names:
			ctx.write( "no projectiles in the air\n" )
		for name in names.keys():
			ctx.write( "%s x%d\n" % ( name, names[name] ) )
		return 1

	def cmdReset( self, ctx, cmd ):
		"""Clears the history."""
		self.__clear()
		ctx.write( "history cleared\n" )
		return 1

	#
	# Collection
	#

	def __findOwner( self, pos ):
		"""Python does not tell who fired: uses the nearest gunner.
		If two different vehicles are plausible, it prefers to accuse nobody.
		"""
		limit = self.__config['ownerDistance']
		found = []
		for p in bf2.playerManager.getPlayers():
			try:
				if p.isAIPlayer() or not p.isAlive():
					continue
				veh = p.getVehicle()
				if not veh:
					continue
				root = bf2.objectManager.getRootParent( veh )
				if self.__config['gunnerOnly'] and root.templateName == veh.templateName:
					continue
				dist = distance( root.getPosition(), pos )
			except Exception:
				continue
			if dist <= limit:
				found.append( ( dist, p.index, p, root ) )
		if not found:
			return None
		found.sort()	# index is unique, so the objects are never compared
		if len( found ) > 1 and found[1][0] < found[0][0] * 2 + 5:
			return None
		return ( found[0][2], found[0][3] )

	def __scan( self, now ):
		for obj in bf2.objectManager.getObjectsOfType( PROJECTILE_CLASS ):
			template = obj.templateName.lower()
			if template not in self.__templates:
				continue
			pos = obj.getPosition()
			known = 0
			for f in self.__active:
				if f.obj is obj or ( f.template == template and distance( f.lastPos(), pos ) < 0.01 ):
					known = 1
					break
			if known:
				continue
			f = Flight( obj, template, now, pos )
			owner = self.__findOwner( pos )
			if owner is not None:
				( player, root ) = owner
				f.name = player.getName()
				f.vehicle = root.templateName
				f.ping = player.getPing()
				f.key = f.name
			self.__active.append( f )

	def __sample( self, f, now ):
		"""Returns 0 when the flight has ended."""
		try:
			if hasattr( f.obj, 'isValid' ) and not f.obj.isValid():
				return 0
			pos = f.obj.getPosition()
		except Exception:
			return 0
		step = distance( pos, f.lastPos() )
		if step > 0.01:
			# impossible jump: the object was destroyed or reused
			if step > 50.0 + 400.0 * ( now - f.samples[-1][0] ):
				return 0
			f.samples.append( ( now, pos[0], pos[1], pos[2] ) )
			f.moved = now
		return now - f.moved < STALE_TIME and now - f.start < MAX_FLIGHT_TIME

	def __finish( self, f ):
		f.obj = None
		if len( f.samples ) < MIN_SAMPLES:
			return
		try:
			f.map = bf2.gameLogic.getMapName()
		except Exception:
			pass
		f.events = find_events( turn_rates( f.samples ), float( self.__config['turnRate'] ) )
		f.turns = len( f.events )
		parts = pulse_ticks( f.samples )
		f.auto = autoclick_run( parts )
		for part in parts:
			if len( part ) > len( f.clicks ):
				f.clicks = part
		f.repeats = repeated_gaps( f.clicks )
		f.tick = ( f.samples[-1][0] - f.start ) / ( len( f.samples ) - 1 )
		f.events = f.events[:MAX_EVENTS]
		self.__writeTrack( f )
		f.samples = f.samples[:1] + f.samples[-1:]
		if f.key is None:
			self.__unattributed += 1
			return
		if f.key not in self.__players:
			self.__makeRoom()
			self.__players[f.key] = PlayerRecord( f.name )
		rec = self.__players[f.key]
		rec.total += 1
		rec.last = f.start
		self.__pending.append( [ f, rec.flights[:] ] )
		rec.flights.append( f )
		size = max( 2, self.__config['historySize'] )
		if len( rec.flights ) > size:
			del rec.flights[0]

	def __makeRoom( self ):
		if len( self.__players ) < MAX_PLAYERS:
			return
		oldest = None
		for key in self.__players.keys():
			if oldest is None or self.__players[key].last < self.__players[oldest].last:
				oldest = key
		del self.__players[oldest]

	#
	# Comparison: one pair of flights per update() so the server does not stall
	#

	def __compareStep( self ):
		( f, others ) = self.__pending[0]
		if not f.clockDone:
			f.clockDone = 1
			if self.__config['clockFlights'] > 0:
				f.clock = clock_profile( f.clicks )
			return
		if others:
			other = others.pop()
			result = match_events( f.events, other.events,
				self.__config['timeToleranceMs'] / 1000.0,
				self.__config['angleTolerancePct'] / 100.0,
				self.__config['minEvents'] )
			if result is not None:
				f.matches.append( result )
			return
		del self.__pending[0]
		if self.__isSuspicious( f ):
			rec = self.__players.get( f.key )
			if rec is not None:
				rec.flagged += 1
				if self.__isAlert( rec ):
					self.mm.warn( "missiletv: possible macro by %s (%d of the last %d flights) - %s" % (
						f.name, self.__recent( rec ), len( rec.flights ), self.__describe( f ) ) )
		if self.__isAuto( f ):
			rec = self.__players.get( f.key )
			if rec is not None and self.__recentAuto( rec ) >= self.__config['alertFlights']:
				self.mm.warn( "missiletv: possible autoclick by %s (%d of the last %d flights) - %s" % (
					f.name, self.__recentAuto( rec ), len( rec.flights ), self.__describe( f ) ) )
			if rec is not None:
				self.__act( rec, f )
		rec = self.__players.get( f.key )
		if rec is not None and f.clock is not None and self.__isClock( rec ):
			self.mm.warn( "missiletv: possible clicker program by %s (%s)" % ( f.name, self.__clockText( rec ) ) )
			self.__actClock( rec, f )
		self.__writeLog( f )

	def __isSuspicious( self, f ):
		return len( f.matches ) >= self.__config['minRepeats']

	def __findPlayer( self, name ):
		for p in bf2.playerManager.getPlayers():
			try:
				if not p.isAIPlayer() and p.getName() == name:
					return p
			except Exception:
				pass
		return None

	def __adminLevel( self, player ):
		"""Level given by mm_admin_core on connect. None = could not read it."""
		try:
			return int( player.PrivilegesData.adminLevel )
		except Exception:
			return None

	def __isExempt( self, rec, player ):
		need = self.__config['exemptLevel']
		if need < 1:
			return 0
		level = self.__adminLevel( player )
		if level is None:
			if not rec.noLevel:
				rec.noLevel = 1
				self.mm.warn( "missiletv: mm_admin_core level of %s not available, not punished" % rec.name.strip() )
			return 1
		return level >= need

	def __warn( self, player, msg ):
		"""Only the player sees it."""
		host.sgl_sendTextMessage( player.index, 14, 1, COLOR + "WARNING:" + COLOR + " " + msg, 0 )

	def __msg( self, msg ):
		"""Everyone sees it."""
		mm_utils.msg_server( COLOR + "MissileTV:" + COLOR + " " + msg )

	def __act( self, rec, flight ):
		"""Warns and, on the last warning, kicks."""
		if self.__action < 1:
			return
		fresh = 0
		for f in rec.flights:
			if f.start > rec.since:
				fresh += self.__weight( f )
		need = self.__config['alertFlights']
		if rec.warned > 0:
			need = max( 1, self.__config['nextFlights'] )
		if fresh < need:
			return
		if self.__punish( rec, self.__action, WARN_TEXT, "autoclick" ):
			rec.since = flight.start

	def __actClock( self, rec, flight ):
		"""Same warnings for the fixed clock check."""
		action = min( self.__action, self.__config['clockAction'] )
		if action < 1:
			return
		pace = self.__clockIndex( rec )
		if not self.__followsClock( flight, pace ):
			return
		fresh = 0
		for f in rec.flights:
			if f.start > rec.clockSince and self.__followsClock( f, pace ):
				fresh += 1
		if fresh < max( 1, self.__config['nextFlights'] ):
			return
		if self.__punish( rec, action, WARN_CLOCK, "clicker program" ):
			rec.clockSince = flight.start

	def __punish( self, rec, action, text, reason ):
		"""Next warning or kick. Returns 0 if the player has left or is exempt."""
		player = self.__findPlayer( rec.name )
		if player is None or self.__isExempt( rec, player ):
			return 0
		name = rec.name.strip()
		limit = max( 1, self.__config['kickAtWarning'] )
		if action >= 2 and rec.warned + 1 >= limit:
			# if they come back still using the macro, the next warning is a kick
			rec.warned = limit - 1
			rec.kicked += 1
			# same format as doKillPlayer in mm_admin_core
			mm_utils.msg_server( "\xa73   %sKicked [%s %s %s] by [%s MissileTV %s]. Reason: [%s TV macro %s]%s" % (
				COLOR, COLOR, name, COLOR, COLOR, COLOR, COLOR, COLOR, COLOR ) )
			self.mm.warn( "missiletv: kicking %s for %s" % ( name, reason ) )
			self.__kicks.append( [ host.timer_getWallTime() + self.__config['kickDelay'], rec.name ] )
		else:
			rec.warned += 1
			count = "%d" % rec.warned
			if action >= 2:
				count = "%d/%d" % ( rec.warned, limit )
			self.mm.warn( "missiletv: warning %s to %s" % ( count, name ) )
			self.__warn( player, "%s (%s)" % ( text, count ) )
			if self.__config['publicWarnings']:
				self.__msg( "%s possible TV macro (%s)" % ( name, count ) )
		return 1

	def __runKicks( self, now ):
		keep = []
		for kick in self.__kicks:
			if now < kick[0]:
				keep.append( kick )
				continue
			# look it up again: the index may now belong to another player
			player = self.__findPlayer( kick[1] )
			if player is not None:
				host.rcon_invoke( "admin.kickPlayer %d" % player.index )
		self.__kicks = keep

	def __recent( self, rec ):
		"""Flagged flights among the ones stored in the history."""
		n = 0
		for f in rec.flights:
			if self.__isSuspicious( f ):
				n += 1
		return n

	def __isAuto( self, f ):
		limit = self.__config['autoclickRun']
		if limit > 0 and f.auto[0] >= limit and f.auto[1] >= self.__config['autoclickTwos']:
			return 1
		limit = self.__config['autoRepeats']
		return limit > 0 and f.repeats[0] >= REPEAT_TWOS and f.repeats[0] + f.repeats[1] >= limit

	def __weight( self, f ):
		if not self.__isAuto( f ):
			return 0
		strong = self.__config['strongTwos']
		if strong > 0 and f.auto[1] >= strong:
			return 2
		strong = self.__config['strongRepeats']
		if strong > 0 and self.__config['autoRepeats'] > 0 and f.repeats[0] >= REPEAT_TWOS and f.repeats[0] + f.repeats[1] >= strong:
			return 2
		return 1

	def __clock( self, rec ):
		"""Fixed clock over the stored flights: (flights, score 0-100, ms per click)."""
		profiles = []
		tick = 0.0
		for f in rec.flights:
			if f.clock is not None:
				profiles.append( f.clock )
				tick += f.tick
		n = len( profiles )
		if not n:
			return ( 0, 0, 0 )
		( score, pace ) = common_clock( profiles )
		return ( n, int( score * 100 ), int( pace * tick / n * 1000 + 0.5 ) )

	def __clockIndex( self, rec ):
		profiles = [ f.clock for f in rec.flights if f.clock is not None ]
		return int( ( common_clock( profiles )[1] - CLOCK_MIN ) / CLOCK_STEP + 0.5 )

	def __followsClock( self, f, index ):
		return f.clock is not None and f.clock[index] >= CLOCK_OWN

	def __isClock( self, rec ):
		need = self.__config['clockFlights']
		( n, score, ms ) = self.__clock( rec )
		return need > 0 and n >= need and score >= self.__config['clockScore']

	def __clockText( self, rec ):
		return "clock %d%% at %d ms in %d flights" % ( self.__clock( rec )[1], self.__clock( rec )[2], self.__clock( rec )[0] )

	def __recentAuto( self, rec ):
		n = 0
		for f in rec.flights:
			if self.__isAuto( f ):
				n += 1
		return n

	def __isAlert( self, rec ):
		return self.__recent( rec ) >= self.__config['alertFlights']

	def __summary( self, rec ):
		text = "%s: %d of %d flights flagged (%d in the last %d)" % (
			rec.name, rec.flagged, rec.total, self.__recent( rec ), len( rec.flights ) )
		if self.__isAlert( rec ):
			text += " [ALERT]"
		auto = self.__recentAuto( rec )
		if auto:
			text += ", autoclick in %d" % auto
		if auto >= self.__config['alertFlights']:
			text += " [AUTOCLICK ALERT]"
		if self.__clock( rec )[0]:
			text += ", " + self.__clockText( rec )
		if self.__isClock( rec ):
			text += " [CLOCK]"
		if rec.warned or rec.kicked:
			text += ", warnings %d, kicks %d" % ( rec.warned, rec.kicked )
		return text

	def __bestMatch( self, f ):
		best = ( 0, 0.0 )
		for m in f.matches:
			if m[0] > best[0]:
				best = m
		return best

	def __describe( self, f ):
		( n, err ) = self.__bestMatch( f )
		text = "%s ping %d, %.1fs, %d curves, autoclick %d/%d, repeats %d+%d, matches %d flight(s)" % (
			f.vehicle, f.ping, f.samples[-1][0] - f.start, f.turns, f.auto[0], f.auto[1], f.repeats[0], f.repeats[1], len( f.matches ) )
		if n:
			text += ", %d events with average error of %d ms" % ( n, int( err * 1000 + 0.5 ) )
		if self.__isSuspicious( f ):
			text += " [FLAGGED]"
		if self.__isAuto( f ):
			text += " [AUTOCLICK]"
		return text

	#
	# Files
	#

	def __append( self, key, header, lines ):
		name = self.__config[key]
		if not name:
			return
		try:
			fh = open( name, 'a' )
			try:
				if fh.tell() == 0:
					fh.write( header + '\n' )
				fh.write( '\n'.join( lines ) + '\n' )
			finally:
				fh.close()
		except IOError:
			self.mm.error( "missiletv: could not write '%s', disabling it" % name )
			self.__config[key] = ''

	def __csv( self, text ):
		return '"%s"' % str( text ).replace( '"', '""' )

	def __writeLog( self, f ):
		( n, err ) = self.__bestMatch( f )
		clock = ( 0, 0, 0 )
		is_clock = 0
		rec = self.__players.get( f.key )
		if rec is not None:
			clock = self.__clock( rec )
			is_clock = int( self.__isClock( rec ) )
		self.__append( 'logFile',
			'start,map,player,vehicle,ping,duration_s,events,matching_flights,matching_events,error_ms,flagged,even_run,two_tick_gaps,autoclick,clicks,clock_flights,clock_score,clock_ms,clock,pairs_2,pairs_3',
			[ "%d,%s,%s,%s,%d,%.2f,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d" % (
				f.start, self.__csv( f.map ), self.__csv( f.name ), self.__csv( f.vehicle ), f.ping,
				f.samples[-1][0] - f.start, f.turns, len( f.matches ),
				n, int( err * 1000 + 0.5 ), int( self.__isSuspicious( f ) ), f.auto[0], f.auto[1], int( self.__isAuto( f ) ),
				len( f.clicks ), clock[0], clock[1], clock[2], is_clock, f.repeats[0], f.repeats[1] ) ] )

	def __writeTrack( self, f ):
		lines = []
		for s in f.samples:
			lines.append( "%.3f,%s,%.3f,%.3f,%.3f,%.3f" % ( f.start, self.__csv( f.name ), s[0] - f.start, s[1], s[2], s[3] ) )
		self.__append( 'trackFile', 'start,player,t,x,y,z', lines )

	#
	# ModManager
	#

	def init( self ):
		"""Starts the module."""
		self.__config = self.mm.getModuleConfig( configDefaults )
		self.__templates = {}
		for name in self.__config['templates']:
			self.__templates[name.lower()] = 1
		self.__action = self.__config['action']
		if self.__action and host.ss_getParam( 'ranked' ) and not self.__config['allowRanked']:
			self.mm.warn( "missiletv: ranked server, warnings and kick disabled (allowRanked 0)" )
			self.__action = 0
		self.__clear()
		self.mm.registerRconCmdHandler( 'missiletv', { 'method': self.cmdExec, 'subcmds': self.__cmds, 'level': 1 } )
		self.mm.registerUpdates( self.update )
		self.__state = 1

	def shutdown( self ):
		"""Stops the module."""
		self.mm.unregisterUpdates( self.update )
		self.mm.unregisterRconCmdHandler( 'missiletv' )
		self.__clear()
		self.__state = 2

	def update( self ):
		"""Called on every server tick: keep it light."""
		if 1 != self.__state:
			return
		try:
			now = host.timer_getWallTime()
			if self.__kicks:
				self.__runKicks( now )
			if self.__active:
				keep = []
				for f in self.__active:
					if self.__sample( f, now ):
						keep.append( f )
					else:
						self.__finish( f )
				self.__active = keep
			if now >= self.__nextScan:
				self.__nextScan = now + SCAN_INTERVAL
				self.__scan( now )
			elif self.__pending:
				self.__compareStep()
		except Exception:
			# drop the work in progress; must not flood the log on every tick
			self.__errors += 1
			self.__active = []
			self.__pending = []
			self.__kicks = []
			if self.__errors <= 5:
				self.mm.error( "missiletv: error in update", True )

def mm_load( modManager ):
	"""Creates and returns the module object."""
	return MissileTV( modManager )
