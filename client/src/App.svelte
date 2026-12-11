<script>
  let credits = 2500;
  let bet = 10;
  let spinCount = 0;
  let isSpinning = false;
  // V1 display inventory only; this visual demo is not connected to RGS math.
  const symbols = [
    { id: 'SKULL', icon: '☠', name: 'Skull', tone: 'bone' },
    { id: 'RAVEN', icon: '🩸', name: 'Raven', tone: 'crimson' },
    { id: 'MASK', icon: '🎭', name: 'Mask', tone: 'violet' },
    { id: 'J', icon: '✦', name: 'J', tone: 'gold' },
    { id: 'Q', icon: '🐻', name: 'Q', tone: 'steel' },
    { id: 'K', icon: '♜', name: 'K', tone: 'ember' },
    { id: 'A', icon: '𖤐', name: 'A', tone: 'ice' },
    { id: 'SCATTER', icon: '☄', name: 'Scatter', tone: 'crimson' }
  ];
  let board = Array.from({ length: 49 }, (_, i) => symbols[(i * 5 + Math.floor(i / 7) * 3 + 1) % symbols.length]);
  const initialBoard = [...board];

  function spin() {
    if (isSpinning || credits < bet) return;
    isSpinning = true;
    credits -= bet;
    spinCount += 1;
    board = board.map((_, i) => symbols[(Math.floor(Math.random() * symbols.length) + i + spinCount) % symbols.length]);
    window.setTimeout(() => { isSpinning = false; }, 850);
  }
  function changeBet(delta) {
    bet = Math.max(1, Math.min(100, bet + delta));
  }
</script>

<svelte:head>
  <title>VIOLENT NIGHT — Survive the Night</title>
  <meta name="description" content="A cinematic 7×7 cluster slot experience." />
</svelte:head>

<div class="game-shell">
  <div class="ambient ambient-one"></div><div class="ambient ambient-two"></div>
  <header class="topbar">
    <a class="brand" href="/" aria-label="Violent Night home">
      <span class="brand-mark">V<span>N</span></span>
      <span class="brand-copy"><strong>VIOLENT NIGHT</strong><small>THE NIGHT HAS TEETH</small></span>
    </a>
    <div class="top-actions">
      <div class="status"><i></i> DEMO MODE</div>
      <button class="icon-button" aria-label="Sound settings">♫</button>
      <button class="icon-button" aria-label="Game menu">☰</button>
    </div>
  </header>

  <main>
    <section class="hero-line">
      <div><p class="eyebrow">AFTER DARK, NOTHING IS SAFE</p><h1>THE NIGHT <em>BITES BACK.</em></h1></div>
      <div class="round-tag"><span>01</span><div><b>THE BLOOD MOON</b><small>7 × 7 · CLUSTER CHAOS</small></div></div>
    </section>

    <section class="game-layout">
      <aside class="side-panel left-panel">
        <div class="panel-kicker">NIGHTFALL PROTOCOL</div>
        <div class="moon-art"><div class="moon"></div><span class="moon-cut"></span><i></i></div>
        <h2>WHEN THE<br/><em>MOON TURNS RED</em></h2>
        <p>Every shadow hides a story. Every cluster brings the chaos closer.</p>
        <div class="feature-line"><span class="feature-icon">✦</span><div><b>CLUSTER PAYS</b><small>Connect. Destroy. Repeat.</small></div></div>
        <div class="feature-line"><span class="feature-icon">↗</span><div><b>MAX WIN</b><small>UP TO 50,000×</small></div></div>
      </aside>

      <section class="machine">
        <div class="machine-top"><span>SECTOR 07 / NIGHT CITY</span><span class="live-dot">● LIVE FEED</span></div>
        <div class="board-frame">
          <div class="board-glow"></div>
          <div class:spinning={isSpinning} class="board" aria-label="7 by 7 demo symbol grid">
            {#each board as symbol, i}
              <div class="cell {symbol.tone}" class:featured={i === 10 || i === 11 || i === 18 || i === 25} style="--delay:{(i % 7) * 35}ms">
                <span>{symbol.icon}</span>
                {#if symbol.id === 'SCATTER'}<small>SCATTER</small>{/if}
              </div>
            {/each}
          </div>
          <div class="board-corner corner-tl"></div><div class="board-corner corner-tr"></div>
          <div class="board-corner corner-bl"></div><div class="board-corner corner-br"></div>
        </div>
        <div class="board-caption"><span><i></i> 49 CELLS ACTIVE</span><span>NO SAFE ZONE</span></div>
        <div class="control-deck">
          <div class="bet-control"><label>YOUR WAGER</label><div class="bet-row"><button onclick={() => changeBet(-1)} aria-label="Decrease bet">−</button><strong>{bet.toFixed(2)}</strong><button onclick={() => changeBet(1)} aria-label="Increase bet">+</button></div></div>
          <div class="spin-wrap"><button class="spin-button" onclick={spin} disabled={isSpinning || credits < bet}><span>{isSpinning ? 'THE NIGHT MOVES' : 'SPIN THE NIGHT'}</span><small>{isSpinning ? 'HOLD YOUR BREATH' : 'PRESS TO PLAY'}</small></button></div>
          <div class="balance"><label>AVAILABLE CREDITS</label><strong>{credits.toLocaleString('en-US', { minimumFractionDigits: 2 })}</strong><small>DEMO CREDITS</small></div>
        </div>
      </section>

      <aside class="side-panel right-panel">
        <div class="panel-kicker">THE DARKNESS RISES</div>
        <div class="multiplier"><small>SUPER FREE SPINS START</small><strong>2<span>×</span></strong><i>V1 MODE</i></div>
        <div class="divider"></div>
        <div class="mode-card"><span class="mode-icon">☽</span><div><b>NATURAL BONUS</b><small>4+ UNIQUE SCATTERS · 10 FREE SPINS</small></div><span class="lock">⌑</span></div>
        <div class="mode-card"><span class="mode-icon red">✹</span><div><b>REGULAR BONUS BUY</b><small>50× BASE BET · 10 FREE SPINS</small></div><span class="lock">⌑</span></div>
        <div class="mode-card"><span class="mode-icon purple">✧</span><div><b>SUPER FREE SPINS</b><small>100× BASE BET · STARTS AT 2×</small></div><span class="lock">⌑</span></div>
        <div class="warning-note"><span>!</span><p>THIS IS A VISUAL DEVELOPMENT DEMO. NO REAL-MONEY PLAY OR PAYOUTS.</p></div>
      </aside>
    </section>

    <footer class="footer"><span>VIOLENT NIGHT © 2026</span><span>BUILT FOR THE FEARLESS</span><span>7×7 CLUSTER ENGINE · DEVELOPMENT BUILD</span></footer>
  </main>
</div>
