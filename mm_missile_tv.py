# vim: ts=4 sw=4 noexpandtab
"""Detector de macro em misseis TV: autoclique e curvas repetidas.

AUTOCLIQUE (Controls.con, c_GIOk ... 0.0334): cada clique da um novo alvo ao
missil. Com a macro os cliques caem em um tique do servidor sim, outro nao, e
os intervalos entre correcoes viram multiplos exatos de 2 tiques. Na mao eles
sao irregulares.

CURVAS REPETIDAS:
Grava a trajetoria de cada missil TV no servidor, transforma as curvas em uma
lista de eventos (quando comecou / parou de virar, para que lado e quantos
graus) e compara com os voos anteriores do MESMO jogador. Uma pessoa repete o
desenho da manobra, mas nao os tempos; uma macro repete os dois.

Por padrao o modulo SO REGISTRA. Aviso no chat e kick sao opcionais (action).

===== Instalacao =====
 Copie para admin/modules/ e adicione ao modmanager.con:
 modmanager.loadModule "mm_missile_tv"

===== Config (somente inteiros e strings entre aspas) =====
 # Projeteis monitorados. Se usar addTemplate, liste TODOS os desejados.
 mm_missile_tv.addTemplate "agm114_hellfire_tv"
 # Velocidade angular minima para contar como curva (graus/s)
 mm_missile_tv.turnRate 12
 # Diferenca maxima de tempo entre curvas "iguais" (ms)
 mm_missile_tv.timeToleranceMs 35
 # Diferenca maxima no angulo das curvas "iguais" (%)
 mm_missile_tv.angleTolerancePct 20
 # Minimo de eventos de curva coincidentes entre dois voos
 mm_missile_tv.minEvents 8
 # Quantos voos anteriores precisam coincidir para marcar um voo
 mm_missile_tv.minRepeats 3
 # Quantos voos marcados, entre os guardados, para ALERTAR sobre o jogador
 # (um voo marcado sozinho acontece com gente muito regular: nao e prova)
 mm_missile_tv.alertFlights 3
 # Autoclique: intervalos pares seguidos para marcar o voo; 0 desativa
 mm_missile_tv.autoclickRun 8
 # ...e quantos deles precisam ser de exatamente 2 tiques
 mm_missile_tv.autoclickTwos 4
 # O que fazer no alerta de AUTOCLIQUE (curvas repetidas so registram):
 # 0 = so registrar, 1 = so avisar no chat, 2 = avisar e kickar
 mm_missile_tv.action 0
 # Em qual aviso acontece o kick (3 = avisa 1/3, avisa 2/3, kicka no 3/3)
 mm_missile_tv.kickAtWarning 3
 # Voos marcados NOVOS para cada aviso depois do primeiro
 # (o primeiro aviso exige alertFlights)
 mm_missile_tv.nextFlights 2
 # Voo com pelo menos isto de intervalos de 2 tiques vale por dois; 0 desativa
 mm_missile_tv.strongTwos 10
 # 1 = todos veem os avisos, 0 = so o jogador (o kick e sempre publico)
 mm_missile_tv.publicWarnings 1
 # Segundos entre a mensagem e o kick
 mm_missile_tv.kickDelay 5
 # 1 = permite agir tambem em servidor ranked
 mm_missile_tv.allowRanked 0
 # Voos guardados por jogador
 mm_missile_tv.historySize 10
 # Distancia maxima do artilheiro no lancamento (m)
 mm_missile_tv.ownerDistance 40
 # 1 = so considera quem nao esta no assento principal (piloto)
 mm_missile_tv.gunnerOnly 1
 # Arquivos CSV; "" desativa
 mm_missile_tv.logFile "mm_missile_tv3.csv"
 mm_missile_tv.trackFile ""

===== Rcon =====
 missiletv status            estado do modulo
 missiletv report            resumo por jogador
 missiletv player <nome>     ultimos voos de um jogador
 missiletv templates         projeteis no ar agora (descobrir nomes em mods)
 missiletv reset             apaga o historico

===== History =====
 v1.9 - 22/12/2026: kick no formato "Punished" do mm_admin_core

 v1.8 - 22/12/2026: mensagens no formato do mm_vehicle_kit_enforcer:
 WARNING em particular e linha publica com o nome do modulo

 v1.7 - 22/12/2026: voo com sinal muito forte conta em dobro para os avisos
 (na calibracao, clique normal chegou no maximo a 4 intervalos de 2 tiques)

 v1.6 - 22/12/2026: instrucao particular em uma linha so

 v1.5 - 22/12/2026:
 Mensagens curtas: o chat do jogo mostra cerca de 5 linhas de 65 letras, e o
 aviso principal sumia

 v1.4 - 22/12/2026:
 Avisos numerados para todos (1/3, 2/3) e kick no terceiro, no visual do
 mm_admin_core. O jogador recebe em particular como remover a macro.
 Em servidor ranked so age com allowRanked 1

 v1.3 - 22/12/2026:
 Aviso no chat e kick opcionais por autoclique, desligados por padrao e
 bloqueados em servidor ranked

 v1.2 - 22/12/2026:
 Detecta autoclique pelo intervalo entre correcoes, calibrado com 5 voos
 reais (2 normais, 3 com macro). Remove o "ritmo alto" da v1.1, que apontava
 quem joga SEM macro. CSV novo: mm_missile_tv3.csv

 v1.1 - 22/12/2026:
 Mede o ritmo de correcoes (curvas por segundo), para o autoclique do
 Controls.con (c_GIOk ... 0.0334), que nao repete a mesma curva.
 A contagem de curvas nao para mais em 30. CSV novo: mm_missile_tv2.csv

 v1.0 - 22/12/2026:
 Versao inicial
"""

import math

import bf2
import host
import mm_utils

__version__ = 1.9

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
	'action': 0,
	'kickAtWarning': 3,
	'nextFlights': 2,
	'strongTwos': 10,
	'publicWarnings': 1,
	'kickDelay': 5,
	'allowRanked': 0,
	'historySize': 10,
	'ownerDistance': 40,
	'gunnerOnly': 1,
	'logFile': 'mm_missile_tv3.csv',
	'trackFile': ''
}

# mesmo formato do mm_vehicle_kit_enforcer
COLOR = "\xa7C1001"
# ate 60 letras por linha, senao o chat quebra
WARN_TEXT = "Feche o BF2 e remova seu macro"

PROJECTILE_CLASS = 'dice.hfe.world.ObjectTemplate.GenericProjectile'
SCAN_INTERVAL = 0.1		# procura por misseis novos (s)
STALE_TIME = 0.5		# parado por esse tempo = voo terminou (s)
MAX_FLIGHT_TIME = 60.0	# seguranca (s)
MIN_SAMPLES = 15
MAX_EVENTS = 30			# limita o custo da comparacao
MAX_PLAYERS = 200
IGNITION_TICKS = 9		# o inicio do voo e automatico, sem controle do jogador
PULSE_ON = 0.15			# graus por tique: comecou a corrigir
PULSE_OFF = 0.1			# graus por tique: estava parado

#
# Analise (nao depende do jogo)
#

def distance( a, b ):
	return math.sqrt( ( a[0] - b[0] ) ** 2 + ( a[1] - b[1] ) ** 2 + ( a[2] - b[2] ) ** 2 )

def turn_rates( samples ):
	"""[(t, x, y, z)] -> [(t, dt, yaw graus/s, pitch graus/s)]"""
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
			# evita o salto entre 180 e -180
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
		# cos(pitch): em mergulho vertical o yaw nao tem significado
		yaw_rate = ( b[1] - a[1] ) / dt * math.cos( math.radians( heads[i][2] ) )
		rates.append( ( heads[i][0], dt / 2.0, yaw_rate, ( b[2] - a[2] ) / dt ) )
	return rates

def find_events( rates, threshold ):
	"""Eventos de curva: [(t, eixo, estado, graus)], eixo 0=yaw 1=pitch, estado -1/0/1.
	graus e quanto o missil virou ate o proximo evento do mesmo eixo.
	"""
	events = []
	for axis in ( 0, 1 ):
		segs = [ [ None, 0, 0.0, 0 ] ]
		for r in rates:
			value = r[2 + axis]
			state = segs[-1][1]
			# histerese: para sair da curva precisa cair a 60% do limite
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
		# descarta oscilacoes de uma unica amostra e junta segmentos iguais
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
	"""Tiques em que uma correcao comecou com o eixo parado (= clique novo).
	Usa a contagem de posicoes, nao o relogio, que oscila de 28 a 56 ms.
	Retorna uma lista de trechos; um tique perdido inicia outro trecho.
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
			# servidor pulou um tique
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
	"""Maior sequencia de intervalos pares: (tamanho, quantos sao exatamente 2)."""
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

def match_events( ev_a, ev_b, time_tol, angle_tol, min_events ):
	"""Procura o alinhamento em que mais curvas coincidem.
	Retorna (coincidencias, erro medio em s) ou None.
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
			# dentro do trecho coincidente quase tudo tem que coincidir
			span = max( pairs[-1][0] - pairs[0][0], pairs[-1][1] - pairs[0][1] ) + 1
			if n < 0.85 * span:
				continue
			# os angulos tambem tem que bater (o ultimo trecho e cortado no impacto)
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
# Estado
#

class Flight:
	"""Um missil TV, do lancamento ao impacto."""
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
		self.since = 0			# so voos depois disso contam para aviso / kick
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
			'player': { 'method': self.cmdPlayer, 'args': '<nome>', 'level': 10 },
			'templates': { 'method': self.cmdTemplates, 'level': 10 },
			'reset': { 'method': self.cmdReset, 'level': 10 }
		}

	def __clear( self ):
		self.__active = []
		self.__players = {}
		self.__pending = []		# [voo, voos anteriores ainda nao comparados]
		self.__nextScan = 0
		self.__kicks = []
		self.__unattributed = 0
		self.__errors = 0

	#
	# Rcon
	#

	def cmdExec( self, ctx, cmd ):
		"""Detector de macro em misseis TV."""
		return mm_utils.exec_subcmd( self.mm, self.__cmds, ctx, cmd )

	def cmdStatus( self, ctx, cmd ):
		"""Mostra o estado do modulo."""
		total = 0
		for rec in self.__players.values():
			total += rec.total
		ctx.write( "acao: %d, voos analisados: %d, no ar: %d, sem dono: %d, jogadores: %d, erros: %d\n" % (
			self.__action, total, len( self.__active ), self.__unattributed, len( self.__players ), self.__errors ) )
		return 1

	def cmdReport( self, ctx, cmd ):
		"""Resumo por jogador, mais suspeitos primeiro."""
		rows = []
		for rec in self.__players.values():
			rows.append( ( self.__recentAuto( rec ), self.__recent( rec ), rec.name, self.__summary( rec ) ) )
		rows.sort()
		rows.reverse()
		if not rows:
			ctx.write( "nenhum voo registrado\n" )
		for row in rows[:30]:
			ctx.write( row[3] + "\n" )
		return 1

	def cmdPlayer( self, ctx, cmd ):
		"""Ultimos voos de um jogador."""
		want = cmd.strip( '"\' ' ).lower()
		if not want:
			ctx.write( "uso: missiletv player <nome>\n" )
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
			ctx.write( "nenhum voo de '%s'\n" % want )
		return found

	def cmdTemplates( self, ctx, cmd ):
		"""Lista os projeteis no ar neste momento."""
		names = {}
		for obj in bf2.objectManager.getObjectsOfType( PROJECTILE_CLASS ):
			names[obj.templateName] = names.get( obj.templateName, 0 ) + 1
		if not names:
			ctx.write( "nenhum projetil no ar\n" )
		for name in names.keys():
			ctx.write( "%s x%d\n" % ( name, names[name] ) )
		return 1

	def cmdReset( self, ctx, cmd ):
		"""Apaga o historico."""
		self.__clear()
		ctx.write( "historico apagado\n" )
		return 1

	#
	# Coleta
	#

	def __findOwner( self, pos ):
		"""Python nao informa quem disparou: usa o artilheiro mais proximo.
		Se dois veiculos diferentes sao plausiveis, prefere nao acusar ninguem.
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
		found.sort()	# index e unico, entao nunca compara os objetos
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
		"""Retorna 0 quando o voo terminou."""
		try:
			if hasattr( f.obj, 'isValid' ) and not f.obj.isValid():
				return 0
			pos = f.obj.getPosition()
		except Exception:
			return 0
		step = distance( pos, f.lastPos() )
		if step > 0.01:
			# salto impossivel: o objeto foi destruido ou reaproveitado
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
		f.auto = autoclick_run( pulse_ticks( f.samples ) )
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
	# Comparacao: um par de voos por update() para nao travar o servidor
	#

	def __compareStep( self ):
		( f, others ) = self.__pending[0]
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
					self.mm.warn( "missiletv: possivel macro de %s (%d dos ultimos %d voos) - %s" % (
						f.name, self.__recent( rec ), len( rec.flights ), self.__describe( f ) ) )
		if self.__isAuto( f ):
			rec = self.__players.get( f.key )
			if rec is not None and self.__recentAuto( rec ) >= self.__config['alertFlights']:
				self.mm.warn( "missiletv: possivel autoclique de %s (%d dos ultimos %d voos) - %s" % (
					f.name, self.__recentAuto( rec ), len( rec.flights ), self.__describe( f ) ) )
			if rec is not None:
				self.__act( rec, f )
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

	def __warn( self, player, msg ):
		"""So o jogador ve."""
		host.sgl_sendTextMessage( player.index, 14, 1, COLOR + "WARNING:" + COLOR + " " + msg, 0 )

	def __msg( self, msg ):
		"""Todos veem."""
		mm_utils.msg_server( COLOR + "MissileTV:" + COLOR + " " + msg )

	def __act( self, rec, flight ):
		"""Avisa todos e, no ultimo aviso, kicka."""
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
		player = self.__findPlayer( rec.name )
		if player is None:
			return
		rec.since = flight.start
		name = rec.name.strip()
		limit = max( 1, self.__config['kickAtWarning'] )
		if self.__action >= 2 and rec.warned + 1 >= limit:
			# se voltar e continuar com a macro, o proximo aviso ja e kick
			rec.warned = limit - 1
			rec.kicked += 1
			# mesmo formato do doKillPlayer do mm_admin_core
			mm_utils.msg_server( "\xa73   %sKicked [%s %s %s] by [%s MissileTV %s]. Reason: [%s macro TV %s]%s" % (
				COLOR, COLOR, name, COLOR, COLOR, COLOR, COLOR, COLOR, COLOR ) )
			self.mm.warn( "missiletv: kick de %s por autoclique" % name )
			self.__kicks.append( [ host.timer_getWallTime() + self.__config['kickDelay'], rec.name ] )
		else:
			rec.warned += 1
			count = "%d" % rec.warned
			if self.__action >= 2:
				count = "%d/%d" % ( rec.warned, limit )
			self.mm.warn( "missiletv: aviso %s para %s" % ( count, name ) )
			self.__warn( player, "%s (%s)" % ( WARN_TEXT, count ) )
			if self.__config['publicWarnings']:
				self.__msg( "%s possivel macro TV (%s)" % ( name, count ) )

	def __runKicks( self, now ):
		keep = []
		for kick in self.__kicks:
			if now < kick[0]:
				keep.append( kick )
				continue
			# procura de novo: o indice pode ter passado para outro jogador
			player = self.__findPlayer( kick[1] )
			if player is not None:
				host.rcon_invoke( "admin.kickPlayer %d" % player.index )
		self.__kicks = keep

	def __recent( self, rec ):
		"""Voos marcados entre os guardados no historico."""
		n = 0
		for f in rec.flights:
			if self.__isSuspicious( f ):
				n += 1
		return n

	def __isAuto( self, f ):
		limit = self.__config['autoclickRun']
		return limit > 0 and f.auto[0] >= limit and f.auto[1] >= self.__config['autoclickTwos']

	def __weight( self, f ):
		if not self.__isAuto( f ):
			return 0
		strong = self.__config['strongTwos']
		if strong > 0 and f.auto[1] >= strong:
			return 2
		return 1

	def __recentAuto( self, rec ):
		n = 0
		for f in rec.flights:
			if self.__isAuto( f ):
				n += 1
		return n

	def __isAlert( self, rec ):
		return self.__recent( rec ) >= self.__config['alertFlights']

	def __summary( self, rec ):
		text = "%s: %d de %d voos marcados (%d nos ultimos %d)" % (
			rec.name, rec.flagged, rec.total, self.__recent( rec ), len( rec.flights ) )
		if self.__isAlert( rec ):
			text += " [ALERTA]"
		auto = self.__recentAuto( rec )
		if auto:
			text += ", autoclique em %d" % auto
		if auto >= self.__config['alertFlights']:
			text += " [ALERTA AUTOCLIQUE]"
		if rec.warned or rec.kicked:
			text += ", avisos %d, kicks %d" % ( rec.warned, rec.kicked )
		return text

	def __bestMatch( self, f ):
		best = ( 0, 0.0 )
		for m in f.matches:
			if m[0] > best[0]:
				best = m
		return best

	def __describe( self, f ):
		( n, err ) = self.__bestMatch( f )
		text = "%s ping %d, %.1fs, %d curvas, autoclique %d/%d, igual a %d voo(s)" % (
			f.vehicle, f.ping, f.samples[-1][0] - f.start, f.turns, f.auto[0], f.auto[1], len( f.matches ) )
		if n:
			text += ", %d eventos com erro medio de %d ms" % ( n, int( err * 1000 + 0.5 ) )
		if self.__isSuspicious( f ):
			text += " [MARCADO]"
		if self.__isAuto( f ):
			text += " [AUTOCLIQUE]"
		return text

	#
	# Arquivos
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
			self.mm.error( "missiletv: nao consegui gravar '%s', desativando" % name )
			self.__config[key] = ''

	def __csv( self, text ):
		return '"%s"' % str( text ).replace( '"', '""' )

	def __writeLog( self, f ):
		( n, err ) = self.__bestMatch( f )
		self.__append( 'logFile',
			'inicio,mapa,jogador,veiculo,ping,duracao_s,eventos,voos_iguais,eventos_iguais,erro_ms,marcado,pares_seguidos,de_2_tiques,autoclique',
			[ "%d,%s,%s,%s,%d,%.2f,%d,%d,%d,%d,%d,%d,%d,%d" % (
				f.start, self.__csv( f.map ), self.__csv( f.name ), self.__csv( f.vehicle ), f.ping,
				f.samples[-1][0] - f.start, f.turns, len( f.matches ),
				n, int( err * 1000 + 0.5 ), int( self.__isSuspicious( f ) ), f.auto[0], f.auto[1], int( self.__isAuto( f ) ) ) ] )

	def __writeTrack( self, f ):
		lines = []
		for s in f.samples:
			lines.append( "%.3f,%s,%.3f,%.3f,%.3f,%.3f" % ( f.start, self.__csv( f.name ), s[0] - f.start, s[1], s[2], s[3] ) )
		self.__append( 'trackFile', 'inicio,jogador,t,x,y,z', lines )

	#
	# ModManager
	#

	def init( self ):
		"""Inicia o modulo."""
		self.__config = self.mm.getModuleConfig( configDefaults )
		self.__templates = {}
		for name in self.__config['templates']:
			self.__templates[name.lower()] = 1
		self.__action = self.__config['action']
		if self.__action and host.ss_getParam( 'ranked' ) and not self.__config['allowRanked']:
			self.mm.warn( "missiletv: servidor ranked, aviso e kick desativados (allowRanked 0)" )
			self.__action = 0
		self.__clear()
		self.mm.registerRconCmdHandler( 'missiletv', { 'method': self.cmdExec, 'subcmds': self.__cmds, 'level': 1 } )
		self.mm.registerUpdates( self.update )
		self.__state = 1

	def shutdown( self ):
		"""Para o modulo."""
		self.mm.unregisterUpdates( self.update )
		self.mm.unregisterRconCmdHandler( 'missiletv' )
		self.__clear()
		self.__state = 2

	def update( self ):
		"""Chamado a cada ciclo do servidor: manter leve."""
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
			# descarta o que estava em andamento; nao pode encher o log a cada ciclo
			self.__errors += 1
			self.__active = []
			self.__pending = []
			self.__kicks = []
			if self.__errors <= 5:
				self.mm.error( "missiletv: erro no update", True )

def mm_load( modManager ):
	"""Cria e devolve o objeto do modulo."""
	return MissileTV( modManager )
