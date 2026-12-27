# Dashboard MCP 同步清单

业务仓库独立构建。下表指向各自仓库内唯一的可执行清单，治理仓库不复制业务实现。清单只描述能力，不授予权限。

| 仓库 | 清单 | 检查范围 |
|---|---|---|
| investment-research-dashboard | docs/mcp/coverage.json | 每个有组件的页面到数据集的映射、独立服务、排除理由 |
| investment-research-dashboard | docs/mcp/contracts.json | OpenAPI GET 参数和响应模型、数据集字段说明、筛选项、重点上游模型 |
| stock-analyzer | docs/mcp-provider.json | api.py 中 Dashboard GET 签名及五项正式规则常量 |

## 本轮盘点

本地 29 个页面中，26 个映射到研究数据集，隐形冠军使用独立服务，登录和用户管理不开放。48 个注册数据集均已映射。自选、持仓、博主、订阅和系统状态沿用独立授权。产业链维护使用独立编辑权限。页面映射代表有对应研究数据，不能推断页面每个字段、图表、诊断、编辑或推送功能都已开放。

| 研究范围 | 可读内容 |
|---|---|
| 市场、行业和题材 | 全球、科技、行业、美股隔夜、市场结构、盘中强弱、股票行情、板块及成分 |
| 资金 | 资本披露、回购注销、减持窗口、资本优选池与五模块模拟收益、资金流、ETF、两融、质押、私募、席位 |
| 选股 | 五模块、跟踪、涨停天梯及复盘、策略实验室模拟持有期收益 |
| 信息 | 事件、告警、新闻、投研信息库、产业链和公司研究 |

## 开发验收

1. 先确定是复用、新增、独立权限还是排除。更新页面映射。检查新增接口、返回字段、日期、单位、空值、版本和分页。即使 URL 未变也需评估业务含义。
2. 公开市场研究使用只读查询。后端和 MCP 复用校验模型，记录摘要和明细范围。默认禁止给已有凭证追加数据集。写入、推送、交易、账户与凭证管理不在此范围。
3. 在业务仓库运行对应 CI 的 MCP compatibility 命令。Dashboard 需本地已迁移的隔离 PostgreSQL。差异先补读取、说明和测试，再逐项核对并更新清单。可在 Dashboard 使用 PYTHONPATH=backend:backend/tests 调用 test_mcp_coverage.contracts()，在 stock-analyzer 使用 PYTHONPATH=tests 调用 test_mcp_provider.contracts() 查看现值。禁止直接覆盖清单消除失败。
4. 自动扫描只识别已声明路由、模型、参数和规则。动态字典内容、现有页面内新加的标签和计算含义仍需在 Change 中逐项说明并补业务用例。例外不通过追加客户端权限解决。

## 发布验证

准备时运行现有 verify-ci。发布器核对对应 main SHA、当次 CI 任务及专项步骤，不能用其他提交或旧执行结果替代。已授权正式部署后，按已授权范围传入明确日期与变更数据集。凭证由现有运行环境的 DASHBOARD_AI_TOKEN 提供，命令与日志不包含令牌。

```sh
python3 scripts/check_mcp.py https://dashboard.example/api/ai/v1/mcp YYYY-MM-DD stage_high low_stability
```

命令只调用 list_datasets、get_market_snapshot 和 query_dataset，适用于有默认视图和可比较计数的数据集。选股需与观察日相同。无样本、过期、无法读取或计数不一致时检查失败。部分覆盖如实显示。需要指定筛选条件的视图另按相同参数对照实际页面。没有授权时记录未验证并保持权限不变。
