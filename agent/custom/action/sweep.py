from __future__ import annotations

import traceback
from typing import Any

from maa.agent.agent_server import AgentServer
from maa.context import Context
from maa.custom_action import CustomAction
from maa.pipeline import JActionType, JClick, JOCR, JRecognitionType

from .general import interruptible_sleep, log_message, parse_params, stop_requested


@AgentServer.custom_action("AutoSweepManager")
class AutoSweepManager(CustomAction):
    """自动扫荡管理器：接管关卡详情后的扫荡循环控制。

    流程：
      1. 自动战斗可用性确认（未解锁则通知失败）
      2. 开启扫荡选项（OCR 识别"打开/关闭"）
      3. 设置本轮扫荡次数并检查体力
      4. 点击开始（含保底体力确认）→ 编队 → 结算 → 物品
      5. 回到步骤 2 继续下一轮，直到体力不足或刷满指定次数

    参数通过节点 ``attach`` 传入（``pipeline_override`` 对 ``attach`` 按顶层键合并，
    所以「刷取方式」「刷取次数」「自动战斗倍率」等选项可以各写一个键而互不覆盖），
    ``custom_action_param`` 作为兼容回退，两者同时存在时 attach 优先：

    - ``sweep_mode``: 刷取方式，``"exhaust"`` 用尽体力（默认）/ ``"count"`` 指定次数
    - ``sweep_count``: 指定次数模式下的总刷取次数（正整数，默认 1）
    - ``batch_size``: 游戏内单次扫荡次数，``"auto"`` 表示最大次数，或 ``1``-``6``
      （``"auto"`` 时按体力自动递减）
    """

    # 扫荡开关 OCR 区域
    SWEEP_SWITCH_ROI = [820, 520, 185, 30]
    # 关闭体力不足弹窗按钮（参考 MaaKEDR FarmResources.CheckStamina）
    CLOSE_STAMINA_TARGET = [125, 592, 10, 9]
    # 游戏内单次扫荡次数上限
    MAX_BATCH = 6
    # 点击「准备快速战斗」后等待界面响应的轮询次数与间隔（秒）
    # 弹窗有渲染延迟，需轮询等待；超时未响应则交由后续流程处理
    MAX_WAIT_TRIES = 10
    WAIT_INTERVAL = 0.5
    # 刷取方式
    MODE_EXHAUST = "exhaust"
    MODE_COUNT = "count"

    def run(
        self, context: Context, argv: CustomAction.RunArg
    ) -> CustomAction.RunResult:
        try:
            return self._run(context, argv)
        except Exception:
            # 异常必须显式返回失败，否则会被 ctypes 静默忽略导致误判成功
            traceback.print_exc()
            return CustomAction.RunResult(success=False)

    def _run(
        self, context: Context, argv: CustomAction.RunArg
    ) -> CustomAction.RunResult:
        params = self._load_params(context, argv)
        batch_size = self._normalize_batch_size(params.get("batch_size"))
        sweep_mode = self._normalize_mode(params.get("sweep_mode"))
        sweep_count = self._as_positive_int(params.get("sweep_count"))

        if stop_requested(context):
            return CustomAction.RunResult(success=False)

        # 刷取方式：用尽体力（不限制轮数）/ 指定次数（累计刷满 N 次）
        if sweep_mode == self.MODE_COUNT:
            if sweep_count is None:
                log_message("[AutoSweepManager] 刷取次数无效，按 1 次处理")
                sweep_count = 1
            log_message(f"[AutoSweepManager] 刷取方式: 指定次数，共 {sweep_count} 次")
        else:
            log_message("[AutoSweepManager] 刷取方式: 用尽体力")
        log_message(f"[AutoSweepManager] 游戏内单次扫荡次数: {batch_size}")

        # ── 0. 等待关卡详情界面加载完成（能识别到扫荡开关即视为就绪）──
        # 避免在加载动画中过早执行 Check_unlock 导致误判
        if not self._wait_stage_ready(context):
            if stop_requested(context):
                return CustomAction.RunResult(success=False)
            # 长时间识别不到扫荡开关：可能关卡未解锁 → 解锁检查确认
            if self._check_unlock(context):
                context.run_task("AutoSweepFailed_lock")
            return CustomAction.RunResult(success=False)

        # ── 1. 自动战斗可用性确认 ──
        if self._check_unlock(context):
            context.run_task("AutoSweepFailed_lock")
            return CustomAction.RunResult(success=False)

        # remaining：还需要刷取的次数；None 表示用尽体力（不限制轮数）
        remaining: int | None = sweep_count if sweep_mode == self.MODE_COUNT else None
        # current_batch：游戏内当前的扫荡次数；None 表示未知（首次进入）
        # 跨轮次维护——体力不足递减后不再自动升回去，否则每轮都白减一次
        current_batch: int | None = None
        # base_batch：游戏内单次扫荡次数的上限（auto 取最大）
        base_batch = self.MAX_BATCH if batch_size == "auto" else batch_size
        # 已扫荡次数（仅指定次数模式统计）
        swept = 0

        while True:
            if stop_requested(context):
                log_message("[AutoSweepManager] 收到停止请求，结束扫荡循环")
                return CustomAction.RunResult(success=False)
            if remaining is not None and remaining <= 0:
                log_message(f"[AutoSweepManager] 已刷满指定次数 {swept} 次，任务完成")
                return CustomAction.RunResult(success=True)

            # ── 2. 开启扫荡选项 ──
            if not self._ensure_sweep_enabled(context):
                return CustomAction.RunResult(success=False)

            # ── 3. 设置本轮次数并检查体力 ──
            target = self._next_batch(base_batch, remaining, current_batch)
            ok, target, current_batch = self._setup_batch(
                context,
                target,
                current_batch,
                reduce_on_shortage=batch_size == "auto"
                or sweep_mode == self.MODE_COUNT,
            )
            if not ok:
                if stop_requested(context):
                    return CustomAction.RunResult(success=False)
                # 体力不足且无法继续 → 成功完成任务（指定次数模式会保留已刷次数）
                if remaining is not None:
                    log_message(
                        f"[AutoSweepManager] 体力不足，已刷 {swept}/{sweep_count} 次，结束扫荡"
                    )
                else:
                    log_message("[AutoSweepManager] 体力不足，结束扫荡")
                return CustomAction.RunResult(success=True)

            # ── 4. 开始扫荡（进入编队界面；若体力不足则由弹窗拦截）──
            if stop_requested(context):
                return CustomAction.RunResult(success=False)
            context.run_task("AutoSweep_Click_Start")
            # 点击后等待界面响应：进入编队界面 → 点击开始战斗走完结算；
            # 出现体力不足弹窗 → 关掉弹窗回到步骤 2 降次重试。
            # 弹窗有渲染延迟，必须轮询等待，不能只查一次（否则会误判体力充足）。
            stamina_hit = False
            for _ in range(self.MAX_WAIT_TRIES):
                if self._check_stamina2(context):
                    stamina_hit = True
                    break
                if self._in_team_screen(context):
                    break  # 已进入编队界面，体力充足
                if not interruptible_sleep(context, self.WAIT_INTERVAL):
                    return CustomAction.RunResult(success=False)

            if stamina_hit:
                # 保底确认到体力不足弹窗 → 关闭后按模式处理
                self._close_stamina_dialog(context)
                if batch_size != "auto" and sweep_mode != self.MODE_COUNT:
                    # 用尽体力 + 固定单次次数：与旧行为一致，直接结束
                    return CustomAction.RunResult(success=True)
                if target <= 1:
                    log_message("[AutoSweepManager] 次数已降到 1 仍体力不足，结束扫荡")
                    if remaining is not None:
                        log_message(f"[AutoSweepManager] 已刷 {swept}/{sweep_count} 次")
                    return CustomAction.RunResult(success=True)
                # 与 Check_Stamina 判定体力不足时一致：次数 -1 后重试
                current_batch = self._set_batch(context, target - 1, current_batch)
                if current_batch is None:
                    return CustomAction.RunResult(success=False)
                continue

            # 体力充足 → 编队 → 结算 → 物品（由 pipeline 处理）
            if stop_requested(context):
                return CustomAction.RunResult(success=False)
            context.run_task("AutoSweep_Click_Start2")

            swept += target
            if remaining is not None:
                remaining -= target
                log_message(
                    f"[AutoSweepManager] 本轮扫荡 {target} 次，累计 {swept}/{sweep_count} 次"
                )

            # ── 5. 回到步骤 2 继续下一轮 ──

    # ------------------------------------------------------------------
    # 参数
    # ------------------------------------------------------------------
    def _load_params(
        self, context: Context, argv: CustomAction.RunArg
    ) -> dict[str, Any]:
        """合并参数：custom_action_param（兼容回退）+ 节点 attach（优先）。"""
        merged: dict[str, Any] = dict(parse_params(argv.custom_action_param))
        merged.update(self._read_attach(context, argv))
        return merged

    def _read_attach(
        self, context: Context, argv: CustomAction.RunArg
    ) -> dict[str, Any]:
        """读取当前节点的 attach（pipeline_override 时按 key 合并）。"""
        try:
            node = context.get_node_data(argv.node_name) or {}
        except Exception:
            traceback.print_exc()
            return {}
        attach = node.get("attach")
        return attach if isinstance(attach, dict) else {}

    def _normalize_batch_size(self, value: Any) -> int | str:
        """把 batch_size 归一为 "auto" 或 1..MAX_BATCH；非法值按 auto 处理。"""
        text = str(value if value is not None else "auto").strip().lower()
        if text in ("", "auto", "max"):
            return "auto"
        try:
            number = int(text)
        except (TypeError, ValueError):
            log_message(
                f"[AutoSweepManager] 未知的单次扫荡次数 {value!r}，按 auto 处理"
            )
            return "auto"
        return max(1, min(self.MAX_BATCH, number))

    def _normalize_mode(self, value: Any) -> str:
        """把 sweep_mode 归一为用尽体力 / 指定次数。"""
        text = str(value if value is not None else "").strip().lower()
        if text in ("", self.MODE_EXHAUST):
            return self.MODE_EXHAUST
        if text == self.MODE_COUNT:
            return self.MODE_COUNT
        log_message(f"[AutoSweepManager] 未知的刷取方式 {value!r}，按用尽体力处理")
        return self.MODE_EXHAUST

    @staticmethod
    def _as_positive_int(value: Any) -> int | None:
        """转成正整数；非法或非正数返回 None。"""
        try:
            number = int(str(value).strip())
        except (TypeError, ValueError):
            return None
        return number if number > 0 else None

    # ------------------------------------------------------------------
    # 识别与操作
    # ------------------------------------------------------------------
    def _screencap(self, context: Context) -> Any:
        """主动刷新截图并返回"""
        context.tasker.controller.post_screencap().wait()
        return context.tasker.controller.cached_image

    def _check_unlock(self, context: Context) -> bool:
        """识别到自动战斗不可用标识则返回 True"""
        detail = context.run_recognition(
            "AutoSweep_Check_unlock", self._screencap(context)
        )
        return bool(detail and detail.hit)

    def _check_stamina(self, context: Context) -> bool:
        """体力不足（红像素 > 100）则返回 True"""
        detail = context.run_recognition(
            "AutoSweep_Check_Stamina", self._screencap(context)
        )
        return bool(detail and detail.hit)

    def _check_stamina2(self, context: Context) -> bool:
        """保底：识别到体力不足弹窗则返回 True"""
        detail = context.run_recognition(
            "AutoSweep_Check_Stamina2", self._screencap(context)
        )
        return bool(detail and detail.hit)

    def _in_team_screen(self, context: Context) -> bool:
        """是否已进入编队界面（复用 AutoSweep_Click_Start2 的「开始战斗」按钮识别）"""
        detail = context.run_recognition(
            "AutoSweep_Click_Start2", self._screencap(context)
        )
        return bool(detail and detail.hit)

    def _read_sweep_switch(self, context: Context):
        """OCR 读取扫荡开关状态，返回 ("open"|"closed", box) 或 None"""
        image = self._screencap(context)
        detail = context.run_recognition_direct(
            JRecognitionType.OCR,
            JOCR(expected=["打开", "关闭"], roi=self.SWEEP_SWITCH_ROI),
            image,
        )
        if not detail or not detail.hit:
            return None
        for result in detail.all_results:
            text = getattr(result, "text", "") or ""
            if "打开" in text:
                return "open", result.box
            if "关闭" in text:
                return "closed", result.box
        return None

    def _wait_stage_ready(self, context: Context) -> bool:
        """等待关卡详情界面加载完成：能识别到扫荡开关（打开/关闭）即视为就绪。

        在加载动画期间 OCR 识别不到开关，会持续重试；避免过早执行后续检查。
        """
        for _ in range(10):
            if stop_requested(context):
                return False
            state = self._read_sweep_switch(context)
            if state is not None:
                return True  # 已识别到开关 → 界面就绪
        return False

    def _ensure_sweep_enabled(self, context: Context) -> bool:
        """确保扫荡开关已开启；识别到"打开"则点击，识别到"关闭"则返回 True"""
        for _ in range(5):
            if stop_requested(context):
                return False
            state = self._read_sweep_switch(context)
            if state is None:
                continue  # 未识别到，重试
            kind, box = state
            if kind == "closed":
                return True  # 已开启
            if kind == "open":
                context.run_action_direct(
                    JActionType.Click,
                    JClick(),
                    tuple(box),  # box 是 list [x,y,w,h]，转换为 tuple
                    "",
                )
                continue  # 点击后重新确认
        return False

    # ------------------------------------------------------------------
    # 次数控制
    # ------------------------------------------------------------------
    def _next_batch(
        self, base_batch: int, remaining: int | None, current_batch: int | None
    ) -> int:
        """计算本轮扫荡次数。

        不超过单次上限、不超过剩余次数，也不超过上次体力允许的次数
        （体力只会随刷取减少，无需每轮重新尝试更大的次数）。
        """
        limit = base_batch
        if remaining is not None:
            limit = min(limit, remaining)
        if current_batch is not None:
            limit = min(limit, current_batch)
        return max(1, limit)

    def _set_batch(
        self, context: Context, target: int, current: int | None
    ) -> int | None:
        """把游戏内扫荡次数设为 target（1..MAX_BATCH）。

        返回设置后的次数；收到停止请求时返回 None。
        ``current`` 为已知的游戏内当前次数，None 表示未知：此时用最近的
        锚点（最大/最小）归位，减少点击次数。
        """
        target = max(1, min(self.MAX_BATCH, target))
        if current is None:
            if target >= 4:  # 4..6 从最大开始减，1..3 从最小开始加
                context.run_task("AutoSweep_Click_Sweep_max")
                current = self.MAX_BATCH
            else:
                context.run_task("AutoSweep_Click_Sweep_min")
                current = 1
        while current < target:
            if stop_requested(context):
                return None
            context.run_task("AutoSweep_Click_Sweep_plus")
            current += 1
        while current > target:
            if stop_requested(context):
                return None
            context.run_task("AutoSweep_Click_Sweep_minus")
            current -= 1
        return target

    def _setup_batch(
        self,
        context: Context,
        target: int,
        current: int | None,
        reduce_on_shortage: bool,
    ) -> tuple[bool, int, int | None]:
        """设置本轮次数并检查体力。

        返回 (是否继续, 实际次数, 当前游戏内次数)。返回 False 表示体力不足
        （或收到停止请求，调用方可用 stop_requested 区分）。

        reduce_on_shortage 为 True 时（用尽体力 + auto 倍率、或指定次数模式），
        体力不足会递减次数重试；否则（用尽体力 + 固定倍率）直接结束。
        """
        target = max(1, min(self.MAX_BATCH, target))
        current = self._set_batch(context, target, current)
        if current is None:
            return False, target, None
        while self._check_stamina(context):
            if stop_requested(context):
                return False, target, current
            if not reduce_on_shortage or target <= 1:
                return False, target, current
            target -= 1
            current = self._set_batch(context, target, current)
            if current is None:
                return False, target, None
        return True, target, current

    def _close_stamina_dialog(self, context: Context) -> None:
        """点击关闭体力不足弹窗"""
        context.run_action_direct(
            JActionType.Click,
            JClick(),
            tuple(self.CLOSE_STAMINA_TARGET),
            "",
        )
