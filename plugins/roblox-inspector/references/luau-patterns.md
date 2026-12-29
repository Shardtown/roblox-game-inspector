# Luau patterns: avoid and prefer
Illustrative snippets, not drop-in code. Names such as `store`, `profiles` and `PRICES` stand for the project's own modules. Check the official documentation in [the reference map](roblox-sources.md) before relying on an API.

## Remote input (RGI003, RGI004)
Avoid: the client chooses the reward.
```lua
Remote.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount
end)
```
Prefer: the client names an item; the server decides everything else.
```lua
Remote.OnServerEvent:Connect(function(player, itemId)
	if typeof(itemId) ~= "string" then return end
	local price = PRICES[itemId]
	local profile = profiles[player]
	if not price or not profile or not allowRequest(player) then return end
	if profile.coins < price then return end
	profile.coins -= price
	grantItem(profile, itemId)
end)
```
For numbers that must come from the client, also reject NaN (`n ~= n`), infinities, negatives and non-integers.

## Loading and saving (RGI002)
Avoid: a failed read looks like a new player, and the next save erases the real data.
```lua
local ok, data = pcall(function() return store:GetAsync(key) end)
profiles[player] = data or newProfile()
```
Prefer: separate "no data" from "could not read".
```lua
local ok, data = pcall(function() return store:GetAsync(key) end)
if not ok then
	player:Kick("Your data could not be loaded. Please rejoin.")
	return
end
profiles[player] = data or newProfile()
```
Bounded retries should come before the kick. This snippet does not lock sessions: two servers can still overwrite each other.

## Purchase receipts (RGI005)
Avoid: `PurchaseGranted` before the purchase is stored. If the server stops, the player paid for nothing.
```lua
MarketplaceService.ProcessReceipt = function(info)
	giveCoins(info.PlayerId, 100)
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
```
Prefer: grant and remember `PurchaseId` in the same durable write.
```lua
MarketplaceService.ProcessReceipt = function(info)
	local ok, saved = pcall(function()
		return store:UpdateAsync(keyFor(info.PlayerId), function(old)
			local data = old or newProfile()
			data.receipts = data.receipts or {}
			if not data.receipts[info.PurchaseId] then
				data.receipts[info.PurchaseId] = true
				data.coins += 100
			end
			return data
		end)
	end)
	if ok and saved then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
```
The in-memory profile must be brought in line too, or a later autosave can overwrite the purchase. The receipt list also needs a retention policy.

## Loops and connections (RGI006, RGI007)
Avoid: polling, and one more connection on every pass.
```lua
while true do
	button.Activated:Connect(openShop)
	task.wait(1)
end
```
Prefer: connect once and clean up with the owner.
```lua
local connection = button.Activated:Connect(openShop)
screen.Destroying:Once(function()
	connection:Disconnect()
end)
```

## Scheduling (RGI001)
Use `task.wait`, `task.spawn`, `task.defer` and `task.delay`. `task.spawn` runs immediately, unlike the old global `spawn`; use `task.defer` when code relied on running later.
