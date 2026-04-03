import { useEffect, useState } from "react";
import {
  fetchTokenizers,
  getApiBaseUrl,
  tokenize,
  visualize
} from "./api";

const SAMPLE_TEXT =
  "Hello, 你好。This demo compares DeepSeek and GPT tokenizers on the same text.";

function TokenBadge({ token }) {
  return (
    <div className="token-badge">
      <span className="token-id">#{token.id}</span>
      <code>{token.text || "<empty>"}</code>
    </div>
  );
}

function HighlightToken({ token }) {
  const hue = (token.id * 37) % 360;
  const style = {
    "--token-bg": `hsl(${hue} 85% 88%)`,
    "--token-border": `hsl(${hue} 70% 42%)`
  };

  return (
    <span className="highlight-token" style={style} title={`#${token.id}`}>
      {token.text || " "}
    </span>
  );
}

export default function App() {
  const [tokenizers, setTokenizers] = useState([]);
  const [selectedTokenizer, setSelectedTokenizer] = useState("deepseek");
  const [text, setText] = useState(SAMPLE_TEXT);
  const [showTokens, setShowTokens] = useState(true);
  const [withPositions, setWithPositions] = useState(true);
  const [tokenizeResult, setTokenizeResult] = useState(null);
  const [visualizeResult, setVisualizeResult] = useState(null);
  const [loading, setLoading] = useState({
    tokenizers: true,
    tokenize: false,
    visualize: false
  });
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadTokenizers() {
      try {
        const data = await fetchTokenizers();
        if (cancelled) {
          return;
        }
        setTokenizers(data);
        if (data.length > 0) {
          setSelectedTokenizer((current) =>
            data.some((item) => item.name === current) ? current : data[0].name
          );
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError.message);
        }
      } finally {
        if (!cancelled) {
          setLoading((current) => ({ ...current, tokenizers: false }));
        }
      }
    }

    loadTokenizers();
    return () => {
      cancelled = true;
    };
  }, []);

  const currentTokenizerMeta = tokenizers.find(
    (item) => item.name === selectedTokenizer
  );

  async function handleTokenize() {
    setError("");
    setLoading((current) => ({ ...current, tokenize: true }));
    try {
      const data = await tokenize({
        text,
        tokenizer: selectedTokenizer,
        show_tokens: showTokens,
        with_positions: withPositions
      });
      setTokenizeResult(data);
      if (withPositions && data.token_details) {
        setVisualizeResult({
          text: data.text,
          tokenizer: data.tokenizer,
          token_count: data.token_count,
          tokens: data.token_details
        });
      } else {
        setVisualizeResult(null);
      }
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading((current) => ({ ...current, tokenize: false }));
    }
  }

  async function handleVisualize() {
    setError("");
    setLoading((current) => ({ ...current, visualize: true }));
    try {
      const data = await visualize({
        text,
        tokenizer: selectedTokenizer
      });
      setVisualizeResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading((current) => ({ ...current, visualize: false }));
    }
  }

  return (
    <main className="app-shell">
      <section className="dashboard-grid">
        <article className="panel composer-panel">
          <div className="panel-header">
            <div>
              <p className="panel-tag">Compose</p>
              <h2>输入与配置</h2>
            </div>
            <button
              type="button"
              className="ghost-button"
              onClick={() => {
                setText(SAMPLE_TEXT);
                setError("");
              }}
            >
              载入示例
            </button>
          </div>

          <div className="toolbar-row">
            <div className="status-chip">
              <span className="status-label">API</span>
              <code>{getApiBaseUrl()}</code>
            </div>
            <div className="status-chip">
              <span className="status-label">状态</span>
              <strong>{loading.tokenizers ? "读取中" : `${tokenizers.length} 个分词器`}</strong>
            </div>
          </div>

          <label className="field field-fill">
            <span>输入文本</span>
            <textarea
              className="editor-textarea"
              rows="6"
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="输入待分词文本"
            />
          </label>

          <div className="options-row">
            <label className="field-inline">
              <span>分词器</span>
              <select
                value={selectedTokenizer}
                onChange={(event) => setSelectedTokenizer(event.target.value)}
              >
                {tokenizers.map((item) => {
                  const displayName = item.description?.replace(' 分词器', '') || item.name;
                  return (
                    <option key={item.name} value={item.name}>
                      {item.name}({displayName})
                    </option>
                  );
                })}
              </select>
            </label>

            <label className="toggle">
              <input
                type="checkbox"
                checked={showTokens}
                onChange={(event) => setShowTokens(event.target.checked)}
              />
              <span>返回 token 文本</span>
            </label>
            <label className="toggle">
              <input
                type="checkbox"
                checked={withPositions}
                onChange={(event) => setWithPositions(event.target.checked)}
              />
              <span>返回位置信息</span>
            </label>

            <div className="meta-card-inline">
              {currentTokenizerMeta?.vocabulary_size ? (
                <span>词表: {currentTokenizerMeta.vocabulary_size}</span>
              ) : null}
            </div>
          </div>

          <div className="action-row action-row-split">
            <button
              type="button"
              className="primary-button"
              onClick={handleTokenize}
              disabled={!text.trim() || loading.tokenize}
            >
              {loading.tokenize ? "分词中..." : "执行分词"}
            </button>
            <button
              type="button"
              className="secondary-button"
              onClick={handleVisualize}
              disabled={!text.trim() || loading.visualize}
            >
              {loading.visualize ? "生成中..." : "生成高亮"}
            </button>
          </div>

          {error ? <div className="error-banner">{error}</div> : null}
        </article>

        <article className="panel summary-panel">
          <div className="panel-header">
            <div>
              <p className="panel-tag">Result</p>
              <h2>结果概览</h2>
            </div>
            <span className="panel-note">当前请求的即时返回</span>
          </div>

          <div className="stats-grid">
            <div className="stat-card">
              <span>Token 数</span>
              <strong>{tokenizeResult?.token_count ?? 0}</strong>
            </div>
            <div className="stat-card">
              <span>当前分词器</span>
              <strong>{tokenizeResult?.tokenizer ?? selectedTokenizer}</strong>
            </div>
            <div className="stat-card">
              <span>可视化 token</span>
              <strong>{visualizeResult?.token_count ?? tokenizeResult?.token_count ?? 0}</strong>
            </div>
          </div>

          <div className="result-section result-section-stretch">
            <div className="section-headline">
              <h3>Token ID 序列</h3>
            </div>
            <textarea
              className="token-output code-surface"
              rows="4"
              value={tokenizeResult ? tokenizeResult.tokens.join(", ") : ""}
              readOnly
              placeholder="分词结果会显示在这里"
            />
          </div>
        </article>

        <article className="panel visualize-panel-card">
          <div className="panel-header">
            <div>
              <p className="panel-tag">Visualize</p>
              <h2>高亮视图</h2>
            </div>
            <span className="panel-note">
              {visualizeResult?.token_count ?? 0} tokens
            </span>
          </div>
          <div className="visualization-panel">
            {visualizeResult?.tokens?.length ? (
              visualizeResult.tokens.map((item, index) => (
                <HighlightToken
                  key={`${item.id}-${item.start}-${index}`}
                  token={item}
                />
              ))
            ) : (
              <p className="empty-state">点击"生成高亮"或在分词时返回位置信息。</p>
            )}
          </div>
        </article>

        <article className="panel details-panel">
          <div className="panel-header">
            <div>
              <p className="panel-tag">Inspect</p>
              <h2>Token 详情</h2>
            </div>
            <span className="panel-note">
              {tokenizeResult?.token_count ?? 0} 个切分片段
            </span>
          </div>
          {tokenizeResult?.token_details?.length || tokenizeResult?.token_strings?.length ? null : (
            <p className="empty-state-inline">勾选"返回 token 文本"或"返回位置信息"后再执行分词。</p>
          )}
          <div className="token-grid">
            {tokenizeResult?.token_details?.length
              ? tokenizeResult.token_details.map((item, index) => (
                  <TokenBadge
                    key={`${item.id}-${item.start}-${index}`}
                    token={item}
                  />
                ))
              : tokenizeResult?.token_strings?.length
                ? tokenizeResult.token_strings.map((item, index) => (
                    <div className="token-badge" key={`${item}-${index}`}>
                      <span className="token-id">#{tokenizeResult.tokens[index]}</span>
                      <code>{item || "<empty>"}</code>
                    </div>
                  ))
                : null}
          </div>
        </article>
      </section>
    </main>
  );
}
