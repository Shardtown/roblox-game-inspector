-- Deliberately broken example. Do not copy this code into a game.
local MarketplaceService = game:GetService("MarketplaceService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local sellRemote = ReplicatedStorage.Remotes.Sell

-- The client decides how many coins it earns.
sellRemote.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount
end)

-- The purchase is confirmed but never saved.
MarketplaceService.ProcessReceipt = function(receipt)
	local player = game.Players:GetPlayerByUserId(receipt.PlayerId)
	player.leaderstats.Coins.Value += 100
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
